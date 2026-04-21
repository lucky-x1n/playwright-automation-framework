# Playwright 自动化测试框架（非页面对象模式）

一个基于 Playwright 和 pytest 构建的现代化 UI 自动化测试框架，在保留 Playwright 录制功能灵活性的同时，提供企业级的测试管理能力。

## 核心特性

- **无页面对象模式**：直接使用 Playwright API，兼顾最大灵活性与便捷的录制集成能力
- **友好的录制支持**：与 Playwright Codegen 录制功能无缝集成
- **双工作流支持**：可直接编写测试用例，也可将录制内容转换为测试用例
- **企业级特性**：并行执行、HTML 报告、失败自动截图、可配置的测试环境
- **多浏览器支持**：支持 Chromium、Firefox 和 WebKit 浏览器
- **CI/CD 就绪**：轻松集成 GitHub Actions、GitLab CI、Jenkins

## 快速开始

### 1. 安装

```bash
# 克隆或创建项目目录
cd ~/Work/playwright-automation-framework

# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 配置环境（可选）
cp .env.example .env
# 编辑 .env 文件配置自定义参数
```

### 2. 运行示例测试

```bash
# 运行所有测试
python run_tests.py

# 运行测试并生成 HTML 报告
python run_tests.py --html

# 并行运行测试
python run_tests.py --parallel

# 运行指定测试用例
python run_tests.py --test tests/test_example.py
```

## 工作流程

### 工作流 1：直接编写测试用例

直接使用 Playwright API 编写测试用例：

```python
def test_search(page: Page):
    page.goto("https://google.com")
    page.locator("textarea[name='q']").fill("Playwright")
    page.locator("textarea[name='q']").press("Enter")
    expect(page).to_have_title("Playwright - Google 搜索")
```

### 工作流 2：录制内容转换

1. 使用 Playwright Codegen 录制操作流程：
   ```bash
   playwright codegen https://example.com
   ```

2. 将录制文件保存到 `recordings/` 目录

3. 将录制内容转换为测试用例：
   ```bash
   python run_tests.py --convert
   ```

4. 运行转换后的测试用例：
   ```bash
   python run_tests.py --recorded
   ```

### 工作流 3：混合模式

在同一个测试套件中结合直接编写的测试用例和录制转换的用例，最大化提升测试效率。

## 项目结构

```
playwright-automation-framework/
├── config/              # 配置管理目录
├── recordings/          # Playwright 录制文件目录
├── tests/               # 测试用例目录
├── utils/               # 工具类目录（录制转换器、报告助手等）
├── conftest.py          # Pytest 配置文件
├── pytest.ini           # Pytest 配置项
├── requirements.txt     # 项目依赖清单
├── run_tests.py         # 测试运行入口
├── .env.example         # 环境配置模板
└── README.md            # 项目说明文档
```

## 配置说明

### 环境变量

从 `.env.example` 复制创建 `.env` 文件：

```ini
# 浏览器配置
BROWSER=chromium
HEADLESS=True
SLOW_MO=100
VIEWPORT_WIDTH=1920
VIEWPORT_HEIGHT=1080

# 超时配置（毫秒）
NAVIGATION_TIMEOUT=30000
ACTION_TIMEOUT=10000
EXPECT_TIMEOUT=10000

# 测试目标
BASE_URL=https://example.com

# 输出目录
REPORT_DIR=reports
SCREENSHOT_DIR=screenshots
LOG_DIR=logs

# 并行测试配置
PARALLEL_WORKERS=1
```

### 命令行参数

```bash
# 选择浏览器
python run_tests.py --browser firefox

# 非无头模式运行
python run_tests.py --headless false

# 自定义基准 URL
python run_tests.py --base-url https://myapp.com

# 测试用例筛选
python run_tests.py --smoke          # 仅运行冒烟测试
python run_tests.py --recorded       # 仅运行录制转换的测试
python run_tests.py --test tests/test_login.py  # 运行指定测试文件
```

## 高级用法

### 自定义夹具

框架内置以下夹具可供使用：

```python
def test_with_fixtures(browser, context, page):
    # browser: 会话级别的 Playwright 浏览器实例
    # context: 函数级别的浏览器上下文
    # page: 函数级别的页面实例，自动清理
    page.goto("https://example.com")
    # 测试逻辑编写
```

### 失败自动截图

失败的测试用例会自动在 `screenshots/` 目录下生成截图。

### HTML 测试报告

生成详细的 HTML 测试报告：

```bash
python run_tests.py --html
# 报告文件保存至 reports/test_report.html
```

### 并行执行

并行运行测试用例以提升执行速度：

```bash
python run_tests.py --parallel
# 使用 .env 文件中配置的 PARALLEL_WORKERS 数量
```

## 录制转换器

`utils/recorder_converter.py` 工具可将 Playwright 录制文件转换为 pytest 测试用例：

```bash
# 转换单个录制文件
python utils/recorder_converter.py recordings/my_recording.py tests/test_my_recording.py

# 批量转换所有录制文件
python utils/recorder_converter.py --batch recordings tests

# 通过 run_tests.py 集成转换
python run_tests.py --convert
```

## CI/CD 集成

### GitHub Actions 示例

```yaml
name: UI 测试
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: 配置 Python 环境
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
          playwright install chromium
      - name: 运行测试
        run: python run_tests.py --html --parallel --headless true
      - name: 上传测试报告
        uses: actions/upload-artifact@v2
        with:
          name: test-report
          path: reports/
```

## 最佳实践

### 测试用例设计

1. **保持用例聚焦**：一个测试用例对应一个用户场景
2. **命名清晰易懂**：例如 `test_login_with_valid_credentials`（测试使用有效凭证登录）
3. **合理标记用例**：使用 `@pytest.mark.smoke`、`@pytest.mark.recorded` 等标签分类
4. **避免硬等待**：充分利用 Playwright 的自动等待特性
5. **清理测试状态**：确保每个测试用例独立无依赖

### 录制操作规范

1. **录制内容聚焦**：完整录制单个用户操作流程
2. **补充断言逻辑**：录制完成后手动添加验证步骤
3. **参数化测试数据**：将硬编码值替换为变量
4. **处理动态内容**：使用健壮的元素定位器

### 元素定位策略

1. **优先使用文本定位**：`page.get_by_text("提交")`
2. **使用角色定位**：`page.get_by_role("button", name="提交")`
3. **避免脆弱的定位器**：不依赖易变的 CSS 类名
4. **使用 data-testid**：如有提供，优先使用 `page.locator("[data-testid='submit']")`

## 故障排除

### 常见问题

**浏览器无法启动**：
- 检查 Playwright 安装状态：`playwright install chromium`
- 验证浏览器与操作系统的兼容性
- 以有头模式运行调试：`HEADLESS=false`

**测试用例超时**：
- 在 `.env` 中增加超时时间：`NAVIGATION_TIMEOUT=60000`
- 检查网络连接状态
- 确认目标网站可访问

**截图未生成**：
- 检查 `screenshots/` 目录的读写权限
- 确认测试用例确实执行失败
- 检查 `conftest.py` 中的 pytest 钩子配置

### 调试技巧

```bash
# 详细日志输出运行测试
python run_tests.py -v

# 有头模式运行浏览器
python run_tests.py --headless false

# 运行指定测试用例并输出调试信息
python -m pytest tests/test_example.py::test_navigation -v -s

# 使用 Playwright 调试模式
DEBUG=pw:api python run_tests.py
```

## 框架扩展

### 添加自定义夹具

在 `fixtures/` 目录下新增自定义夹具：

```python
# fixtures/custom.py
import pytest

@pytest.fixture
def my_fixture(page):
    # 前置操作
    page.goto("/login")
    yield page
    # 后置清理操作
```

### 自定义报告

扩展 `utils/report_helper.py` 以支持自定义报告格式。

### 扩展工具类

在 `utils/` 目录下添加新工具类，实现特定业务功能。

## 许可证

本项目为开源项目，可用于个人和商业项目。

## 技术支持

如有问题或功能需求，请在项目仓库中提交 Issue。