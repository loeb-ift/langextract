#!/bin/bash
# 新聞分析 API 安裝驗證腳本
# News Analysis API Setup Verification Script

set -e

# 顏色定義
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 配置變數
API_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$API_DIR")"

# 函數定義
print_banner() {
    echo -e "${BLUE}"
    echo "=================================================="
    echo "       新聞分析 API 安裝驗證"
    echo "       News Analysis API Setup Verification"
    echo "=================================================="
    echo -e "${NC}"
}

print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

check_file() {
    local file_path="$1"
    local description="$2"
    
    if [ -f "$file_path" ]; then
        print_status "$description 存在"
        return 0
    else
        print_error "$description 不存在: $file_path"
        return 1
    fi
}

check_directory() {
    local dir_path="$1"
    local description="$2"
    
    if [ -d "$dir_path" ]; then
        print_status "$description 目錄存在"
        return 0
    else
        print_error "$description 目錄不存在: $dir_path"
        return 1
    fi
}

check_executable() {
    local script_path="$1"
    local description="$2"
    
    if [ -x "$script_path" ]; then
        print_status "$description 可執行"
        return 0
    else
        print_error "$description 不可執行: $script_path"
        return 1
    fi
}

verify_project_structure() {
    echo ""
    echo "🔍 檢查項目結構..."
    echo ""
    
    local errors=0
    
    # 檢查主要目錄
    check_directory "$API_DIR/app" "應用程式目錄" || ((errors++))
    check_directory "$API_DIR/app/routers" "路由目錄" || ((errors++))
    check_directory "$API_DIR/app/services" "服務目錄" || ((errors++))
    check_directory "$API_DIR/config" "配置目錄" || ((errors++))
    check_directory "$API_DIR/scripts" "腳本目錄" || ((errors++))
    check_directory "$API_DIR/logs" "日誌目錄" || ((errors++))
    check_directory "$API_DIR/nginx" "Nginx 配置目錄" || ((errors++))
    
    # 檢查核心文件
    check_file "$API_DIR/app/main.py" "主應用程式文件" || ((errors++))
    check_file "$API_DIR/app/models.py" "數據模型文件" || ((errors++))
    check_file "$API_DIR/config/settings.py" "配置文件" || ((errors++))
    check_file "$API_DIR/requirements.txt" "依賴文件" || ((errors++))
    
    # 檢查路由文件
    check_file "$API_DIR/app/routers/health.py" "健康檢查路由" || ((errors++))
    check_file "$API_DIR/app/routers/classification.py" "分類路由" || ((errors++))
    check_file "$API_DIR/app/routers/analysis.py" "分析路由" || ((errors++))
    
    # 檢查服務文件
    check_file "$API_DIR/app/services/news_classifier.py" "新聞分類服務" || ((errors++))
    check_file "$API_DIR/app/services/news_analyzer.py" "新聞分析服務" || ((errors++))
    
    return $errors
}

verify_scripts() {
    echo ""
    echo "🔧 檢查管理腳本..."
    echo ""
    
    local errors=0
    
    # 檢查腳本存在性和可執行性
    check_file "$API_DIR/start_api.sh" "啟動腳本" || ((errors++))
    check_executable "$API_DIR/start_api.sh" "啟動腳本" || ((errors++))
    
    check_file "$API_DIR/stop_api.sh" "停止腳本" || ((errors++))
    check_executable "$API_DIR/stop_api.sh" "停止腳本" || ((errors++))
    
    check_file "$API_DIR/restart_api.sh" "重啟腳本" || ((errors++))
    check_executable "$API_DIR/restart_api.sh" "重啟腳本" || ((errors++))
    
    check_file "$API_DIR/test_api.sh" "測試腳本" || ((errors++))
    check_executable "$API_DIR/test_api.sh" "測試腳本" || ((errors++))
    
    return $errors
}

verify_configuration() {
    echo ""
    echo "⚙️ 檢查配置文件..."
    echo ""
    
    local errors=0
    
    # 檢查配置文件
    check_file "$API_DIR/.env.example" "環境配置範例" || ((errors++))
    check_file "$API_DIR/.env" "環境配置文件" || ((errors++))
    check_file "$API_DIR/nginx/nginx.conf" "Nginx 配置" || ((errors++))
    
    return $errors
}

verify_documentation() {
    echo ""
    echo "📚 檢查文檔文件..."
    echo ""
    
    local errors=0
    
    # 檢查文檔文件
    check_file "$API_DIR/README.md" "說明文檔" || ((errors++))
    check_file "$API_DIR/CHANGELOG.md" "更新日誌" || ((errors++))
    check_file "$API_DIR/.gitignore" "Git 忽略文件" || ((errors++))
    check_file "$API_DIR/setup.py" "安裝腳本" || ((errors++))
    
    return $errors
}

check_python_environment() {
    echo ""
    echo "🐍 檢查 Python 環境..."
    echo ""
    
    local errors=0
    local python_cmd=""
    
    # 按優先順序檢查可用的 Python 版本
    for cmd in python3.11 python3.10 python3.12 python3.9 python3.8 python3; do
        if command -v "$cmd" &> /dev/null; then
            local version=$($cmd -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
            if $cmd -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
                python_cmd="$cmd"
                print_status "找到合適的 Python: $cmd (版本 $version)"
                break
            else
                print_warning "$cmd 版本過低: $version"
            fi
        fi
    done
    
    if [ -n "$python_cmd" ]; then
        print_status "推薦使用: $python_cmd"
        echo "💡 提示: 您可以在啟動腳本中使用 $python_cmd 替代 python3"
    else
        print_error "未找到符合要求的 Python 版本 (>= 3.8)"
        ((errors++))
    fi
    
    # 檢查 pip
    if command -v pip &> /dev/null || command -v pip3 &> /dev/null; then
        print_status "pip 已安裝"
    else
        print_error "pip 未安裝"
        ((errors++))
    fi
    
    return $errors
}

check_dependencies() {
    echo ""
    echo "📦 檢查依賴包..."
    echo ""
    
    # 嘗試導入關鍵依賴
    local packages=("fastapi" "uvicorn" "pydantic" "requests")
    local errors=0
    
    for package in "${packages[@]}"; do
        if python3 -c "import $package" 2>/dev/null; then
            print_status "$package 已安裝"
        else
            print_warning "$package 未安裝 (運行 pip install -r requirements.txt 安裝)"
        fi
    done
    
    return 0  # 依賴包檢查不算作錯誤，只是警告
}

show_summary() {
    local total_errors=$1
    
    echo ""
    echo "=================================================="
    if [ $total_errors -eq 0 ]; then
        echo -e "${GREEN}✅ 驗證完成！所有檢查都通過了。${NC}"
        echo ""
        echo "🚀 您可以開始使用新聞分析 API："
        echo "   1. 安裝依賴: pip install -r requirements.txt"
        echo "   2. 啟動服務: ./start_api.sh"
        echo "   3. 測試服務: ./test_api.sh"
        echo "   4. 查看文檔: http://localhost:8085/docs"
    else
        echo -e "${RED}❌ 驗證失敗！發現 $total_errors 個問題。${NC}"
        echo ""
        echo "請修復上述問題後重新運行驗證。"
    fi
    echo "=================================================="
}

# 主程序
main() {
    print_banner
    
    local total_errors=0
    
    # 執行各項檢查
    verify_project_structure
    total_errors=$((total_errors + $?))
    
    verify_scripts
    total_errors=$((total_errors + $?))
    
    verify_configuration
    total_errors=$((total_errors + $?))
    
    verify_documentation
    total_errors=$((total_errors + $?))
    
    check_python_environment
    total_errors=$((total_errors + $?))
    
    check_dependencies
    # 依賴包檢查不計入錯誤總數
    
    # 顯示總結
    show_summary $total_errors
    
    # 返回錯誤代碼
    exit $total_errors
}

# 執行主程序
main "$@"