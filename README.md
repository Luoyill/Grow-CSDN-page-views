## 📖 项目简介
CSDN博客访问量增加工具是一款用Python开发的桌面应用程序，用于模拟真实用户访问CSDN博客文章，帮助博主增加文章的阅读量。

本项目提供两种运行方式：

- 图形界面版 ( csdn_views_gui.exe ) - 适合普通用户，双击即可运行
- 命令行版 ( csdn_views_bot.py ) - 适合开发者和技术用户 ⚠️ 免责声明 ：本工具仅供学习和测试使用，请勿滥用！频繁访问可能导致IP被封禁。
## ✨ 主要特性
### 核心功能
- 🔄 真实模拟 - 随机切换User-Agent、浏览器指纹、Referer来源，模拟真实用户访问
- ⏱️ 智能间隔 - 8-15秒随机访问间隔，模拟用户阅读行为
- 🛡️ 代理支持 - 支持代理IP池，分散访问来源，降低被封禁风险
- 📊 实时统计 - 显示访问进度、成功/失败次数、成功率
### GUI版本特色
- 🎨 美观界面 - 现代蓝色主题设计
- 👆 操作简单 - 无需命令行，双击即可运行
- 🔐 密码保护 - 需要密码才能使用，防止滥用
- 📝 日志显示 - 实时显示运行日志和进度
## 📥 下载安装
### 方式一：下载压缩包（推荐）
```
dist/csdn_views_gui.zip
```
下载后解压，双击 csdn_views_gui.exe 即可运行。

### 方式二：下载exe文件
```
dist/csdn_views_gui.exe
```
直接双击运行（无需安装）。

### 方式三：从源码运行
```
# 克隆仓库
git clone https://gitee.com/
yibeigen/csdn-increases-access.git

# 安装依赖
pip install requests 
beautifulsoup4 tqdm

# 运行程序
python csdn_views_gui.py
```
## 🚀 使用说明
### 获取密码
1. 微信搜索公众号「 艺杯羹 」
2. 回复「 CSDN 」获取4位数密码
### 使用步骤
1. 双击运行 csdn_views_gui.exe
2. 点击界面上的「ℹ 关于」查看密码获取方式
3. 输入获取的密码
4. 粘贴CSDN文章链接
5. 设置访问次数（建议100-1000）
6. 点击「▶ 开始执行」
7. 等待程序运行完成
### 参数说明
参数 说明 默认值 文章链接 CSDN博客文章URL - 访问次数 要增加的访问量 100 使用代理 是否启用代理IP 否

## 📁 项目结构
```
csdn-increases-access/
├── csdn_views_bot.py        # 命令
行版本源码
├── csdn_views_gui.py        # GUI
版本源码
├── 使用说明.md              # 中文使
用说明
├── 项目策划书.md            # 项目策
划文档
├── dist/
│   ├── csdn_views_gui.exe   # 可执
行文件
│   └── csdn_views_gui.zip   # 压缩
包
└── .gitignore               # Git
忽略配置
```
## 🔧 技术栈
- Python 3.x - 编程语言
- tkinter - GUI图形界面
- requests - HTTP网络请求
- BeautifulSoup - HTML网页解析
- PyInstaller - 程序打包
## ⚠️ 注意事项
1. 合理控制访问量 ：建议单次访问量控制在1000以内
2. 防止IP被封 ：过快的访问频率会导致IP被CSDN封禁
3. 仅供学习测试 ：请勿用于非法用途
4. 访问量延迟显示 ：CSDN访问量可能有几分钟延迟
## 📞 联系方式
- 公众号 ：艺杯羹（发送CSDN获取密码）
- 作者邮箱 ： 3057454077@qq.com
- CSDN主页：[艺杯羹](https://blog.csdn.net/qq_46987323?type=blog)
## 📄 许可证
本项目仅供学习和测试使用，禁止用于任何商业用途或非法行为。

如果本项目对你有帮助，欢迎⭐Star支持！