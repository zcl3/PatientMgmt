@echo off
chcp 65001 >nul
echo ========================================
echo 病人信息管理系统 - 打包脚本
echo ========================================
echo.

echo 正在检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python
    pause
    exit /b 1
)

echo.
echo 正在安装依赖...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo 正在打包程序...
pyinstaller --clean --noconfirm build.spec

echo.
if exist "dist\病人信息管理系统.exe" (
    echo ========================================
    echo 打包成功！
    echo 输出文件: dist\病人信息管理系统.exe
    echo ========================================
) else (
    echo ========================================
    echo 打包失败，请检查错误信息
    echo ========================================
)

pause
