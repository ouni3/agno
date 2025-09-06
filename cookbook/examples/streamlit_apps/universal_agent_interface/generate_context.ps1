# =============================================================================
# --- generate_context.ps1 ---
#
# 目的: 扫描项目目录，查找所有 Python (.py) 和指定的配置文件，
#       然后将它们的内容合并到一个 'full_context.txt' 文件中，
#       以便于将其作为完整的上下文提供给 AI 模型。
#
# 使用方法:
# 1. 将此脚本放置在项目根目录。
# 2. 在 PowerShell 终端中，导航到项目根目录。
# 3. 运行命令: .\generate_context.ps1
#
# =============================================================================

# --- 1. 配置区域 (您可以轻松修改这里) ---

# 定义最终输出的文件名。
$outputFile = "full_context.txt"

# 定义要包含的文件扩展名列表 (注意要包含点 '.')。
$includeExtensions = @(
    ".py",
    # ".json",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".xml",
    ".cfg"
)

# 定义要包含的特定文件名列表 (无论扩展名是什么)。
$includeFilenames = @(
    "Dockerfile",
    ".gitignore",
    "requirements.txt",
    ".env",
    "pyproject.toml"
)

# 定义要完全排除扫描的目录名列表。
$excludeDirs = @(
    "__pycache__",
    ".venv",
    "venv",
    "env",
    ".git",
    "build",
    "dist",
    "docs",
    ".vscode",
    ".idea",
    ".uagi-env"
)


# --- 2. 脚本核心逻辑 (通常无需修改) ---

# 获取脚本所在的目录，作为项目根目录。
$projectRoot = $PSScriptRoot

# 构建用于排除目录的正则表达式模式。
# 这会创建一个像 "(__pycache__|.venv|...)" 这样的模式。
$excludePattern = ($excludeDirs | ForEach-Object { [System.Text.RegularExpressions.Regex]::Escape($_) }) -join '|'
$excludePattern = "\\(" + $excludePattern + ")\\" # 确保匹配的是整个目录路径

Write-Host "🚀 开始扫描项目上下文..."
Write-Host "项目根目录: $projectRoot"

# 如果输出文件已存在，先清空它，以确保每次都是最新的内容。
$outputPath = Join-Path $projectRoot $outputFile
if (Test-Path $outputPath) {
    Clear-Content -Path $outputPath
}

# 使用 Get-ChildItem 获取所有文件，然后进行筛选。
$filesToInclude = Get-ChildItem -Path $projectRoot -Recurse -File | Where-Object {
    # 主要过滤条件: 文件的完整路径不能匹配任何一个需要排除的目录模式。
    $_.FullName -notmatch $excludePattern
} | Where-Object {
    # 次要过滤条件: 文件必须满足扩展名或文件名的包含条件。
    ($includeExtensions -contains $_.Extension) -or ($includeFilenames -contains $_.Name)
}

# 遍历所有筛选出的文件，并将内容追加到输出文件。
foreach ($file in $filesToInclude) {
    # 获取相对于项目根目录的路径，这样在输出中更好看。
    $relativePath = $file.FullName.Replace($projectRoot + "\", "")
    
    Write-Host "  -> 正在添加: $relativePath"
    
    # 写入 AI 友好的文件头。
    "--- FILE: $relativePath ---" | Add-Content -Path $outputPath
    
    # 写入文件内容。
    Get-Content -Path $file.FullName | Add-Content -Path $outputPath
    
    # 写入一个空行作为文件之间的分隔，增加可读性。
    "" | Add-Content -Path $outputPath
}

Write-Host "✅ 成功！项目上下文已生成在 '$outputFile' 文件中。"
Write-Host "总共包含 $($filesToInclude.Count) 个文件。"