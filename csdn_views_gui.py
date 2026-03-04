#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSDN博客访问量增加工具 - GUI图形界面版
用于模拟真实用户访问CSDN博客文章，增加访问量
版本：4.0 GUI版
作者：3057454077@qq.com
"""

import tkinter as tk  # GUI库
from tkinter import ttk, scrolledtext, messagebox  # GUI组件
import threading  # 线程库，用于后台运行任务
import queue  # 队列，用于线程间通信
import requests
import time
import random
import logging
import re
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CSDNViewsBot:
    """
    CSDN博客访问量增加工具的核心类
    负责模拟真实用户行为，访问CSDN博客文章
    """

    def __init__(self, use_proxy=False, proxies_file=None):
        self.base_delay = 8
        self.max_retries = 3

        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/125.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 OPR/111.0.0.0',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 14; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36'
        ]

        self.browser_fingerprints = [
            {
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',
                'Connection': 'keep-alive',
                'DNT': '1',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Ch-Ua': '"Google Chrome";v="125", "Chromium";v="125", "Not?A_Brand";v="24"',
                'Sec-Ch-Ua-Mobile': '?0',
                'Sec-Ch-Ua-Platform': '"Windows"',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0',
                'TE': 'trailers'
            },
            {
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept-Language': 'zh-CN,zh;q=0.9',
                'Connection': 'keep-alive',
                'DNT': '1',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Ch-Ua': '"Microsoft Edge";v="125", "Chromium";v="125", "Not?A_Brand";v="24"',
                'Sec-Ch-Ua-Mobile': '?0',
                'Sec-Ch-Ua-Platform': '"Windows"',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1'
            }
        ]

        self.referers = [
            'https://www.baidu.com/',
            'https://www.google.com/',
            'https://blog.csdn.net/',
            'https://so.csdn.net/so/search?q=',
            'https://www.bing.com/',
            'https://www.sogou.com/',
            'https://www.zhihu.com/',
            'https://segmentfault.com/',
            'https://github.com/',
            'https://stackoverflow.com/'
        ]

        self.use_proxy = use_proxy
        self.proxies_pool = []
        self.available_proxies = []

        if use_proxy and proxies_file:
            self.load_proxies_from_file(proxies_file)

    def load_proxies_from_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                proxies = f.readlines()
            self.proxies_pool = [proxy.strip() for proxy in proxies if proxy.strip()]
            self.available_proxies = self.proxies_pool.copy()
            logger.info(f"成功从文件 {file_path} 加载 {len(self.proxies_pool)} 个代理IP")
        except FileNotFoundError:
            logger.error(f"代理文件 {file_path} 不存在")
            self.proxies_pool = []
            self.available_proxies = []
        except Exception as e:
            logger.error(f"加载代理文件失败：{str(e)}")
            self.proxies_pool = []
            self.available_proxies = []

    def get_random_session(self):
        return requests.Session()

    def get_random_headers(self, url):
        headers = random.choice(self.browser_fingerprints).copy()
        headers['User-Agent'] = random.choice(self.user_agents)

        referer = random.choice(self.referers)
        if referer.endswith('?q='):
            keywords = ['Python', 'Java', 'CSDN', 'Programming', 'Technology', 'Development', 'Crawler']
            referer += random.choice(keywords)

        headers['Referer'] = referer

        for key, value in headers.items():
            if isinstance(value, str):
                headers[key] = value.encode('ascii', 'ignore').decode('ascii')

        return headers

    def get_random_proxy(self):
        if not self.use_proxy or not self.available_proxies:
            return None
        proxy = random.choice(self.available_proxies)
        return {'http': proxy, 'https': proxy}

    def extract_article_id(self, url):
        pattern = r'/details/(\d+)'
        match = re.search(pattern, url)
        if match:
            return match.group(1)
        return None

    def get_blog_views(self, url):
        try:
            headers = self.get_random_headers(url)
            response = requests.get(url, headers=headers, timeout=10, verify=False)

            if response.status_code != 200:
                return None

            html_content = response.text
            patterns = [
                r'readCount\s*[:=]\s*(\d+)',
                r'viewCount\s*[:=]\s*(\d+)',
                r'browseNum\s*[:=]\s*(\d+)',
                r'visitCount\s*[:=]\s*(\d+)',
                r'"readCount"\s*:\s*(\d+)',
                r'"viewCount"\s*:\s*(\d+)',
                r'"browseNum"\s*:\s*(\d+)',
                r'"visitCount"\s*:\s*(\d+)',
                r'reads\s*:\s*(\d+)'
            ]

            for pattern in patterns:
                matches = re.findall(pattern, html_content)
                if matches:
                    return int(matches[0])

            return None
        except Exception as e:
            logger.error(f"获取访问量出错：{str(e)}")
            return None

    def visit_blog(self, url, callback=None):
        for attempt in range(1, self.max_retries + 1):
            try:
                session = self.get_random_session()
                headers = self.get_random_headers(url)
                proxy = self.get_random_proxy()

                proxy_info = f"使用代理: {proxy['http']}" if proxy else "使用本地IP"

                if random.random() < 0.2:
                    csdn_home_url = "https://blog.csdn.net/"
                    session.get(csdn_home_url, headers=self.get_random_headers(csdn_home_url),
                                proxies=proxy, timeout=10, verify=False)
                    time.sleep(random.uniform(1, 3))

                start_time = time.time()
                response = session.get(url, headers=headers, proxies=proxy,
                                      allow_redirects=True, timeout=20, verify=False)
                response_time = time.time() - start_time

                if response.status_code == 200:
                    read_delay = random.uniform(1, 3)
                    time.sleep(read_delay)

                    if random.random() < 0.3:
                        scroll_delay = random.uniform(0.5, 1.5)
                        time.sleep(scroll_delay)

                    if random.random() < 0.1:
                        try:
                            soup = BeautifulSoup(response.text, 'html.parser')
                            links = []
                            for a_tag in soup.find_all('a', href=True):
                                href = a_tag['href']
                                if href.startswith('https://blog.csdn.net/') and 'article/details/' in href:
                                    links.append(href)
                                    break

                            if links:
                                random_link = links[0]
                                new_session = self.get_random_session()
                                new_session.get(random_link, headers=self.get_random_headers(random_link),
                                               proxies=self.get_random_proxy(), timeout=10, verify=False)
                                time.sleep(random.uniform(0.5, 1.5))
                        except Exception as e:
                            pass

                    return True

                elif response.status_code == 403:
                    self.base_delay *= 1.5
                    time.sleep(random.uniform(10, 20))
                    continue
                elif response.status_code == 429:
                    self.base_delay *= 2
                    time.sleep(random.uniform(15, 30))
                    continue
                else:
                    time.sleep(random.uniform(5, 10))
                    continue

            except requests.exceptions.Timeout:
                time.sleep(random.uniform(5, 15))
                continue
            except requests.exceptions.ConnectionError:
                time.sleep(random.uniform(10, 20))
                continue
            except Exception as e:
                time.sleep(random.uniform(5, 15))
                continue

        return False


class CSDNGUI:
    """
    CSDN博客访问量工具的图形界面类
    负责创建和管理GUI界面，提供用户交互界面
    """

    def __init__(self, root):
        """
        初始化GUI界面

        参数说明：
            root: tkinter根窗口对象
        """
        self.root = root
        self.root.title("CSDN博客访问量增加工具 v4.0 GUI版")
        self.root.geometry("900x750")
        self.root.resizable(False, False)

        # 设置窗口背景色
        self.root.configure(bg='#f0f2f5')

        # 设置程序图标（使用默认图标）
        self.setup_styles()

        # 队列用于线程间通信
        self.log_queue = queue.Queue()
        self.progress_queue = queue.Queue()

        # 程序运行状态标志
        self.is_running = False

        # 创建界面组件
        self.create_widgets()

        # 启动日志更新定时器
        self.update_log()

    def setup_styles(self):
        """
        配置界面样式
        """
        # 配置ttk样式
        style = ttk.Style()
        style.theme_use('clam')

        # 配置按钮样式
        style.configure('Start.TButton', font=('微软雅黑', 12, 'bold'), background='#1890ff', foreground='white')
        style.configure('Stop.TButton', font=('微软雅黑', 12, 'bold'), background='#ff4d4f', foreground='white')
        style.configure('TFrame', background='#f0f2f5')

    def create_widgets(self):
        """
        创建界面组件
        """
        # 主容器
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ===== 标题区域 =====
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 20))

        # 主标题
        title_label = tk.Label(
            title_frame,
            text="CSDN博客访问量增加工具",
            font=('微软雅黑', 24, 'bold'),
            fg='#1890ff',
            bg='#f0f2f5'
        )
        title_label.pack()

        # 副标题
        subtitle_label = tk.Label(
            title_frame,
            text="版本 4.0 GUI版 | 请勿滥用，仅供学习测试",
            font=('微软雅黑', 10),
            fg='#8c8c8c',
            bg='#f0f2f5'
        )
        subtitle_label.pack(pady=(5, 0))

        # ===== 输入区域 =====
        input_frame = tk.LabelFrame(
            main_frame,
            text="  任务配置  ",
            font=('微软雅黑', 12, 'bold'),
            bg='#ffffff',
            fg='#1890ff',
            padx=15,
            pady=15
        )
        input_frame.pack(fill=tk.X, pady=(0, 15))

        # 密码输入
        password_row = ttk.Frame(input_frame)
        password_row.pack(fill=tk.X, pady=5)
        ttk.Label(password_row, text="使用密码:", font=('微软雅黑', 11), background='#ffffff').pack(side=tk.LEFT, padx=(0, 10))
        self.password_entry = ttk.Entry(password_row, show='*', font=('微软雅黑', 11), width=25)
        self.password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # CSDN链接输入
        url_row = ttk.Frame(input_frame)
        url_row.pack(fill=tk.X, pady=5)
        ttk.Label(url_row, text="文章链接:", font=('微软雅黑', 11), background='#ffffff').pack(side=tk.LEFT, padx=(0, 10))
        self.url_entry = ttk.Entry(url_row, font=('微软雅黑', 11), width=40)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.url_entry.insert(0, "https://blog.csdn.net/")

        # 访问量输入
        count_row = ttk.Frame(input_frame)
        count_row.pack(fill=tk.X, pady=5)
        ttk.Label(count_row, text="访问次数:", font=('微软雅黑', 11), background='#ffffff').pack(side=tk.LEFT, padx=(0, 10))
        self.count_spinbox = ttk.Spinbox(count_row, from_=1, to=10000, font=('微软雅黑', 11), width=23)
        self.count_spinbox.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.count_spinbox.set(100)

        # 代理设置
        proxy_frame = ttk.Frame(input_frame)
        proxy_frame.pack(fill=tk.X, pady=5)

        self.use_proxy_var = tk.BooleanVar(value=False)
        self.proxy_checkbox = tk.Checkbutton(
            proxy_frame,
            text="使用代理IP",
            variable=self.use_proxy_var,
            font=('微软雅黑', 11),
            bg='#ffffff',
            activebackground='#ffffff'
        )
        self.proxy_checkbox.pack(side=tk.LEFT, padx=(80, 0))

        ttk.Label(proxy_frame, text="代理文件:", font=('微软雅黑', 11), background='#ffffff').pack(side=tk.LEFT, padx=(20, 10))
        self.proxy_entry = ttk.Entry(proxy_frame, font=('微软雅黑', 11), width=30)
        self.proxy_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # ===== 按钮区域 =====
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 15))

        self.start_button = tk.Button(
            button_frame,
            text="▶ 开始执行",
            font=('微软雅黑', 13, 'bold'),
            bg='#52c41a',
            fg='white',
            activebackground='#73d13d',
            activeforeground='white',
            padx=30,
            pady=8,
            cursor='hand2',
            command=self.start_task
        )
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = tk.Button(
            button_frame,
            text="■ 停止任务",
            font=('微软雅黑', 13, 'bold'),
            bg='#ff4d4f',
            fg='white',
            activebackground='#ff7875',
            activeforeground='white',
            padx=30,
            pady=8,
            cursor='hand2',
            command=self.stop_task,
            state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=5)

        # 关于按钮
        self.about_button = tk.Button(
            button_frame,
            text="ℹ 关于",
            font=('微软雅黑', 11),
            bg='#1890ff',
            fg='white',
            activebackground='#40a9ff',
            activeforeground='white',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.show_about
        )
        self.about_button.pack(side=tk.RIGHT, padx=5)

        # ===== 进度显示区域 =====
        progress_frame = tk.LabelFrame(
            main_frame,
            text="  执行进度  ",
            font=('微软雅黑', 12, 'bold'),
            bg='#ffffff',
            fg='#1890ff',
            padx=15,
            pady=10
        )
        progress_frame.pack(fill=tk.X, pady=(0, 15))

        # 进度条
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            length=100,
            mode='determinate',
            style='Horizontal.TProgressbar'
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))

        # 进度文字
        self.progress_label = tk.Label(
            progress_frame,
            text="等待开始任务...",
            font=('微软雅黑', 11),
            bg='#ffffff',
            fg='#595959'
        )
        self.progress_label.pack()

        # 统计信息
        stats_frame = ttk.Frame(progress_frame)
        stats_frame.pack(fill=tk.X, pady=(10, 0))

        self.success_label = tk.Label(
            stats_frame,
            text="成功: 0",
            font=('微软雅黑', 10),
            bg='#ffffff',
            fg='#52c41a'
        )
        self.success_label.pack(side=tk.LEFT, padx=20)

        self.failed_label = tk.Label(
            stats_frame,
            text="失败: 0",
            font=('微软雅黑', 10),
            bg='#ffffff',
            fg='#ff4d4f'
        )
        self.failed_label.pack(side=tk.LEFT, padx=20)

        self.rate_label = tk.Label(
            stats_frame,
            text="成功率: 0%",
            font=('微软雅黑', 10),
            bg='#ffffff',
            fg='#1890ff'
        )
        self.rate_label.pack(side=tk.LEFT, padx=20)

        # ===== 日志区域 =====
        log_frame = tk.LabelFrame(
            main_frame,
            text="  运行日志  ",
            font=('微软雅黑', 12, 'bold'),
            bg='#ffffff',
            fg='#1890ff',
            padx=15,
            pady=10
        )
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            font=('Consolas', 10),
            bg='#1e1e1e',
            fg='#d4d4d4',
            insertbackground='white',
            height=12,
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # 设置日志文字颜色标签
        self.log_text.tag_config('info', foreground='#d4d4d4')
        self.log_text.tag_config('success', foreground='#4ec9b0')
        self.log_text.tag_config('warning', foreground='#dcdcaa')
        self.log_text.tag_config('error', foreground='#f48771')
        self.log_text.tag_config('debug', foreground='#808080')

        # ===== 底部提示 =====
        tip_label = tk.Label(
            main_frame,
            text="提示：访问量可能需要几分钟后才会在CSDN后台完全显示",
            font=('微软雅黑', 9),
            fg='#8c8c8c',
            bg='#f0f2f5'
        )
        tip_label.pack(pady=(10, 0))

    def log_message(self, message, level='info'):
        """
        向日志文本框添加消息

        参数说明：
            message: 日志消息内容
            level: 日志级别 (info/success/warning/error/debug)
        """
        timestamp = time.strftime('%H:%M:%S')
        formatted_message = f"[{timestamp}] {message}\n"

        self.log_text.insert(tk.END, formatted_message, level)
        self.log_text.see(tk.END)

    def update_log(self):
        """
        从队列中读取日志消息并显示
        """
        try:
            while True:
                msg = self.log_queue.get_nowait()
                if msg['type'] == 'log':
                    self.log_message(msg['message'], msg['level'])
                elif msg['type'] == 'progress':
                    self.progress_bar['value'] = msg['value']
                    self.progress_label.config(text=msg['text'])
                elif msg['type'] == 'stats':
                    self.success_label.config(text=f"成功: {msg['success']}")
                    self.failed_label.config(text=f"失败: {msg['failed']}")
                    rate = (msg['success'] / msg['total'] * 100) if msg['total'] > 0 else 0
                    self.rate_label.config(text=f"成功率: {rate:.1f}%")
                elif msg['type'] == 'complete':
                    self.on_task_complete(msg['success'], msg['failed'])
        except queue.Empty:
            pass

        self.root.after(100, self.update_log)

    def validate_input(self):
        """
        验证用户输入

        返回：
            bool: 输入是否有效
        """
        password = self.password_entry.get().strip()
        if password != "3057":
            messagebox.showerror("错误", "密码错误！请输入正确密码")
            return False

        url = self.url_entry.get().strip()
        if not url:
            messagebox.showerror("错误", "请输入CSDN文章链接")
            return False

        if "blog.csdn.net" not in url and "csdn.net" not in url:
            result = messagebox.askyesno("警告", "输入的链接可能不是CSDN博客链接，是否继续？")
            if not result:
                return False

        try:
            count = int(self.count_spinbox.get())
            if count <= 0:
                messagebox.showerror("错误", "访问次数必须大于0")
                return False
            if count > 10000:
                result = messagebox.askyesno("警告", "访问次数超过10000，可能导致IP被封禁，是否继续？")
                if not result:
                    return False
        except ValueError:
            messagebox.showerror("错误", "访问次数必须是整数")
            return False

        return True

    def start_task(self):
        """
        启动任务
        """
        if not self.validate_input():
            return

        self.is_running = True
        self.start_button.config(state=tk.DISABLED, bg='#bfbfbf')
        self.stop_button.config(state=tk.NORMAL, bg='#ff4d4f')

        self.url_entry.config(state=tk.DISABLED)
        self.count_spinbox.config(state=tk.DISABLED)
        self.password_entry.config(state=tk.DISABLED)

        self.log_queue.put({'type': 'log', 'message': '任务已启动', 'level': 'success'})
        self.log_queue.put({'type': 'log', 'message': '注意：本工具仅用于学习和测试，请勿滥用！', 'level': 'warning'})

        thread = threading.Thread(target=self.run_task, daemon=True)
        thread.start()

    def stop_task(self):
        """
        停止任务
        """
        self.is_running = False
        self.log_queue.put({'type': 'log', 'message': '正在停止任务...', 'level': 'warning'})

    def run_task(self):
        """
        在后台线程中执行任务
        """
        url = self.url_entry.get().strip()
        count = int(self.count_spinbox.get())
        use_proxy = self.use_proxy_var.get()
        proxy_file = self.proxy_entry.get().strip() if use_proxy else None

        if use_proxy and proxy_file:
            self.log_queue.put({'type': 'log', 'message': f'使用代理IP，代理文件: {proxy_file}', 'level': 'info'})

        bot = CSDNViewsBot(use_proxy=use_proxy, proxies_file=proxy_file)

        success_count = 0
        failed_count = 0

        for i in range(1, count + 1):
            if not self.is_running:
                self.log_queue.put({'type': 'log', 'message': '任务已停止', 'level': 'warning'})
                break

            if random.random() < 0.15:
                csdn_home_url = "https://blog.csdn.net/"
                bot.visit_blog(csdn_home_url)
                time.sleep(random.uniform(1, 3))

            if bot.visit_blog(url):
                success_count += 1
                status = '成功'
            else:
                failed_count += 1
                status = '失败'

            progress = (i / count) * 100
            self.log_queue.put({
                'type': 'progress',
                'value': progress,
                'text': f"进度: {i}/{count} ({progress:.1f}%)"
            })
            self.log_queue.put({
                'type': 'stats',
                'success': success_count,
                'failed': failed_count,
                'total': i
            })

            if i % 10 == 0:
                self.log_queue.put({
                    'type': 'log',
                    'message': f"已完成 {i}/{count} 次访问 | 成功: {success_count} | 失败: {failed_count}",
                    'level': 'info'
                })

            delay = random.uniform(8, 15)
            time.sleep(delay)

            if random.random() < 0.08:
                pass

        if self.is_running:
            self.log_queue.put({
                'type': 'log',
                'message': f'任务完成！总次数: {count} | 成功: {success_count} | 失败: {failed_count}',
                'level': 'success'
            })

        self.log_queue.put({
            'type': 'complete',
            'success': success_count,
            'failed': failed_count
        })

    def on_task_complete(self, success, failed):
        """
        任务完成后的处理
        """
        self.is_running = False
        self.start_button.config(state=tk.NORMAL, bg='#52c41a')
        self.stop_button.config(state=tk.DISABLED, bg='#bfbfbf')

        self.url_entry.config(state=tk.NORMAL)
        self.count_spinbox.config(state=tk.NORMAL)
        self.password_entry.config(state=tk.NORMAL)

        total = success + failed
        rate = (success / total * 100) if total > 0 else 0

        messagebox.showinfo("任务完成", f"执行完成！\n\n总次数: {total}\n成功: {success}\n失败: {failed}\n成功率: {rate:.1f}%")

    def show_about(self):
        """
        显示关于对话框，包含作者联系信息
        """
        about_text = """CSDN博客访问量增加工具 v4.0 GUI版

功能说明：
模拟真实用户访问CSDN博客文章，增加访问量

注意事项：
本工具仅用于学习和测试，请勿滥用！
频繁访问可能导致IP被封禁，请合理控制访问数量！

========== 联系我们 ==========

公众号：艺杯羹
发送：CSDN
获取：4位数密码

作者邮箱：3057454077@qq.com

如有问题请联系作者！"""

        messagebox.showinfo("关于", about_text)


def main():
    """
    主函数，创建并运行GUI程序
    """
    root = tk.Tk()
    app = CSDNGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
