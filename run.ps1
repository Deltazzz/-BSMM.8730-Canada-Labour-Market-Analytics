[CmdletBinding()]
param([string]$ServerHome)

$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false
$instance = Join-Path $env:LOCALAPPDATA 'JobBankMySQL\instance'
$config = Join-Path $instance 'my.ini'
$dataDir = Join-Path $instance 'data'
$log = Join-Path $instance 'mysql.err'
$port = 3307

function Invoke-Checked {
    param([string]$Program, [string[]]$Arguments, [string]$Step)
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Step failed (exit $LASTEXITCODE)." }
}

function Find-Python {
    foreach ($name in @('py.exe', 'python.exe', 'python3.exe')) {
        $prefix = @()
        if ($name -eq 'py.exe') { $prefix = @('-3') }
        foreach ($command in @(Get-Command $name -CommandType Application -All -ErrorAction SilentlyContinue)) {
            if ($name -ne 'py.exe' -and $command.Source -like '*\Microsoft\WindowsApps\*') { continue }
            & $command.Source @prefix -c 'import sys; sys.exit(not (sys.version_info.major == 3 and sys.version_info >= (3, 11)))'
            if ($LASTEXITCODE -eq 0) {
                return @{ Program = $command.Source; Prefix = $prefix }
            }
        }
    }
    throw 'Install Python 3.11 or later with the Windows py launcher or add Python to PATH.'
}

function Initialize-Python {
    $python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    if (!(Test-Path -LiteralPath $python)) {
        $base = Find-Python
        Invoke-Checked $base.Program ($base.Prefix + @('-m', 'venv', (Join-Path $PSScriptRoot '.venv'))) 'Creating the virtual environment'
    }
    Invoke-Checked $python @('-c', 'import sys; sys.exit(not (sys.version_info.major == 3 and sys.version_info >= (3, 11)))') 'Checking the virtual environment'
    Invoke-Checked $python @('-m', 'pip', 'install', '-r', (Join-Path $PSScriptRoot 'requirements.txt')) 'Installing Python dependencies'
}

function Find-MySql {
    param([string]$RequestedHome)
    $candidates = @()
    if ($RequestedHome) {
        $candidates += $RequestedHome
    } else {
        if (Test-Path -LiteralPath $config) {
            $line = Select-String -LiteralPath $config -Pattern '^basedir=(.+)$' | Select-Object -First 1
            if ($line) { $candidates += $line.Matches[0].Groups[1].Value.Trim('"') }
        }
        $command = Get-Command mysqld.exe -CommandType Application -ErrorAction SilentlyContinue
        if ($command) { $candidates += Split-Path -Parent (Split-Path -Parent $command.Source) }
        foreach ($folder in @((Join-Path $env:LOCALAPPDATA 'JobBankMySQL\server'), (Join-Path $env:ProgramFiles 'MySQL'))) {
            $candidates += @(Get-ChildItem -LiteralPath $folder -Directory -ErrorAction SilentlyContinue |
                Where-Object { $_.Name -like '*8.4*' } | Select-Object -ExpandProperty FullName)
        }
    }
    foreach ($candidate in $candidates) {
        $server = Join-Path $candidate 'bin\mysqld.exe'
        $client = Join-Path $candidate 'bin\mysql.exe'
        if (!(Test-Path -LiteralPath $server) -or !(Test-Path -LiteralPath $client)) { continue }
        $version = & $server --no-defaults --version
        if ($LASTEXITCODE -eq 0 -and $version -match '\b8\.4\.\d+' -and $version -match 'Community') {
            return (Resolve-Path -LiteralPath $candidate).Path
        }
    }
    throw 'MySQL Community Server 8.4 was not found. Extract the Windows ZIP and pass -ServerHome with the directory containing bin\mysqld.exe.'
}

function New-AccountPassword {
    $bytes = New-Object byte[] 32
    $rng = [Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return [Convert]::ToBase64String($bytes)
}

function Get-InstanceSettings {
    # A failed probe is expected while MySQL initializes. Keep the exit status and suppress connection diagnostics.
    $ErrorActionPreference = 'Continue'
    $result = & $mysql @clientOptions '--connect-timeout=2' "--execute=SELECT @@datadir, @@bind_address, @@require_secure_transport, (SELECT COUNT(*) FROM information_schema.plugins WHERE plugin_name='mysqlx' AND plugin_status='ACTIVE'), @@pid_file" 2>$null
    if ($LASTEXITCODE -eq 0) { return ($result -split "\t") }
}

function Confirm-InstanceSettings {
    param([string[]]$Settings)
    $expectedDataPath = [IO.Path]::GetFullPath($dataDir).TrimEnd('\','/')
    if ($Settings.Count -ne 5 -or
        [IO.Path]::GetFullPath($Settings[0]).TrimEnd('\','/') -ne $expectedDataPath -or
        $Settings[1] -ne '127.0.0.1' -or $Settings[2] -ne '1' -or $Settings[3] -ne '0' -or
        [IO.Path]::GetFullPath($Settings[4]) -ne $pidFile) {
        throw 'The server on port 3307 does not match the dedicated Job Bank instance and its loopback/TLS settings.'
    }
}

function Test-LocalPort {
    $client = New-Object Net.Sockets.TcpClient
    try {
        $client.Connect('127.0.0.1', $port)
        return $true
    } catch [Net.Sockets.SocketException] {
        return $false
    } finally { $client.Dispose() }
}

function Start-JobBankMySql {
    $marker = Join-Path $instance 'initialized'
    $bootstrap = Join-Path $instance 'first-start.sql'
    $rootCredential = Join-Path $instance 'root.xml'
    if (Test-LocalPort) {
        if (!(Test-Path -LiteralPath $rootCredential)) { throw 'Port 3307 is already in use by another application.' }
        $env:MYSQL_PWD = (Import-Clixml -LiteralPath $rootCredential).GetNetworkCredential().Password
        $settings = @(Get-InstanceSettings)
        Confirm-InstanceSettings $settings
        Write-Host 'MySQL already running on 127.0.0.1:3307.'
        return
    }

    if (!(Test-Path -LiteralPath $config)) {
        $settings = @('[mysqld]', ('basedir="' + $mysqlHome.Replace('\','/') + '"'),
            ('datadir="' + $dataDir.Replace('\','/') + '"'), ('log-error="' + $log.Replace('\','/') + '"'),
            ('pid-file="' + $pidFile.Replace('\','/') + '"'), "port=$port", 'bind-address=127.0.0.1',
            'mysqlx=0', 'require_secure_transport=ON', 'character-set-server=utf8mb4',
            'collation-server=utf8mb4_0900_bin', 'innodb_buffer_pool_size=256M')
        [IO.File]::WriteAllLines($config, $settings, [Text.UTF8Encoding]::new($false))
    }

    if (!(Test-Path -LiteralPath $marker) -and !(Test-Path -LiteralPath $bootstrap)) {
        if (Test-Path -LiteralPath $dataDir) { throw "Partial MySQL initialization. Inspect $log before retrying." }
        Write-Host 'Initializing the dedicated MySQL instance...'
        $rootPassword = New-AccountPassword
        $loaderPassword = New-AccountPassword
        foreach ($account in @(@{User='root'; Password=$rootPassword}, @{User='jobbank_loader'; Password=$loaderPassword})) {
            $secure = ConvertTo-SecureString $account.Password -AsPlainText -Force
            [PSCredential]::new($account.User, $secure) | Export-Clixml -LiteralPath (Join-Path $instance ($account.User + '.xml'))
        }
        $sql = @("ALTER USER 'root'@'localhost' IDENTIFIED BY '$rootPassword';",
            "CREATE USER IF NOT EXISTS 'jobbank_loader'@'localhost' IDENTIFIED BY '$loaderPassword';",
            'CREATE DATABASE IF NOT EXISTS jobbank CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_bin;')
        [IO.File]::WriteAllLines($bootstrap, $sql, [Text.UTF8Encoding]::new($false))
    }

    if (!(Test-Path -LiteralPath $dataDir)) {
        if (Test-Path -LiteralPath $marker) { throw "The initialized MySQL data directory is missing: $dataDir" }
        Invoke-Checked $mysqld @("--defaults-file=$config", "--basedir=$mysqlHome", '--initialize-insecure') 'MySQL initialization'
    }
    $env:MYSQL_PWD = (Import-Clixml -LiteralPath $rootCredential).GetNetworkCredential().Password
    $arguments = @("--defaults-file=""$config""", "--basedir=""$mysqlHome""", "--datadir=""$dataDir""",
        "--pid-file=""$pidFile""", "--port=$port", '--bind-address=127.0.0.1', '--mysqlx=OFF', '--require-secure-transport=ON')
    if (!(Test-Path -LiteralPath $marker)) { $arguments += "--init-file=""$bootstrap""" }
    Write-Host 'Starting MySQL and waiting for an authenticated TLS connection...'
    $server = Start-Process -FilePath $mysqld -ArgumentList $arguments -WindowStyle Hidden -PassThru
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($timer.Elapsed.TotalSeconds -lt 120) {
        if ($server.HasExited) { throw "MySQL exited during startup. See $log" }
        if (Test-LocalPort) {
            $settings = @(Get-InstanceSettings)
            if ($settings.Count) {
                Confirm-InstanceSettings $settings
                if (!(Test-Path -LiteralPath $marker)) { [IO.File]::WriteAllText($marker, 'ready') }
                if (Test-Path -LiteralPath $bootstrap) { Remove-Item -LiteralPath $bootstrap }
                Write-Host 'MySQL ready on 127.0.0.1:3307.'
                return
            }
        }
        Start-Sleep -Milliseconds 500
    }
    throw "MySQL did not accept a root connection within 120 seconds. See $log"
}

$savedPassword = $env:MYSQL_PWD
$lock = $null
Push-Location -LiteralPath $PSScriptRoot
try {
    $mysqlHome = Find-MySql $ServerHome
    $mysqld = Join-Path $mysqlHome 'bin\mysqld.exe'
    $mysql = Join-Path $mysqlHome 'bin\mysql.exe'
    $pidFile = Join-Path $instance 'server.pid'
    $clientOptions = @('--no-defaults', '--host=127.0.0.1', "--port=$port", '--user=root',
        '--ssl-mode=REQUIRED', '--batch', '--raw', '--skip-column-names')

    Write-Host '[1/4] Preparing Python'
    Initialize-Python
    $python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
    [IO.Directory]::CreateDirectory($instance) | Out-Null
    $lock = [IO.File]::Open((Join-Path $instance 'startup.lock'), 'OpenOrCreate', 'ReadWrite', 'None')

    Write-Host '[2/4] Starting the dedicated MySQL instance'
    Start-JobBankMySql
    $loaderGrant = "GRANT SELECT, INSERT, DELETE, CREATE, DROP, REFERENCES, CREATE VIEW, SHOW VIEW ON jobbank.* TO 'jobbank_loader'@'localhost';"
    Invoke-Checked $mysql ($clientOptions + "--execute=$loaderGrant") 'Configuring the loader account'
    $readerCheck = "SELECT Host FROM mysql.user WHERE User='jobbank_reader' AND Host <> 'localhost';"
    $otherReaderHosts = Invoke-Checked $mysql ($clientOptions + "--execute=$readerCheck") 'Checking reader account scope'
    if ($otherReaderHosts) { throw 'The dedicated instance has a reader account for a host other than localhost. Review that account before continuing.' }

    Write-Host '[3/4] Acquiring releases, loading data and running SQL analysis'
    $rootPassword = $env:MYSQL_PWD
    $env:MYSQL_PWD = $savedPassword
    Invoke-Checked $python @('src\pipeline.py', '--download') 'Data pipeline'
    $env:MYSQL_PWD = $rootPassword
    $readerSql = @(
        "CREATE USER IF NOT EXISTS 'jobbank_reader'@'localhost' IDENTIFIED BY '' REQUIRE SSL;",
        "ALTER USER 'jobbank_reader'@'localhost' IDENTIFIED BY '' REQUIRE SSL;",
        "REVOKE ALL PRIVILEGES, GRANT OPTION FROM 'jobbank_reader'@'localhost';",
        "GRANT SELECT ON jobbank.powerbi_postings TO 'jobbank_reader'@'localhost';"
    ) -join ' '
    Invoke-Checked $mysql ($clientOptions + "--execute=$readerSql") 'Configuring the local read-only account'
    $env:MYSQL_PWD = $savedPassword

    Write-Host '[4/4] Verifying inputs, MySQL and analytical results'
    Invoke-Checked $python @('src\verify.py') 'Data verification'
    Write-Host 'Finished. Open the supplied PBIX in Power BI Desktop and select Home > Refresh.'
} finally {
    $env:MYSQL_PWD = $savedPassword
    if ($lock) { $lock.Dispose() }
    Pop-Location
}
