#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CSDN博客访问量增加工具 - 优化版
用于模拟真实用户访问CSDN博客文章，增加访问量
版本：4.0
作者：3057454077@qq.com
"""

import requests  # 用于发送HTTP请求
import time  # 用于时间控制
import random  # 用于生成随机数
import logging  # 用于日志记录
import re  # 用于正则表达式匹配
from tqdm import tqdm  # 用于显示进度条
from bs4 import BeautifulSoup  # 用于解析HTML
import argparse  # 用于命令行参数解析
import sys  # 用于系统相关操作

# 配置日志系统，记录程序运行过程中的重要信息
logging.basicConfig(
    level=logging.INFO,  # 设置日志级别为INFO
    format='%(asctime)s - %(levelname)s - %(message)s'  # 设置日志格式
)
logger = logging.getLogger(__name__)  # 创建日志记录器


class CSDNViewsBot:
    """
    CSDN博客访问量增加工具的核心类
    负责模拟真实用户行为，访问CSDN博客文章
    """

    def __init__(self, use_proxy=False, proxies_file=None):
        """
        初始化爬虫实例
        
        参数说明：
            use_proxy: 是否使用代理IP，默认为False
            proxies_file: 代理IP文件路径，每行一个代理IP，格式：http://ip:port
        """
        # 设置基础延迟时间（秒），用于控制访问频率
        self.base_delay = 8  # 基础延迟8秒
        
        # 设置最大重试次数，当访问失败时会重试
        self.max_retries = 3
        
        # 定义User-Agent列表，模拟不同浏览器访问
        # User-Agent是浏览器标识，服务器通过它识别客户端类型
        self.user_agents = [
            # Chrome浏览器（Windows系统）
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
            
            # Edge浏览器（Windows系统）
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/125.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/124.0.0.0 Safari/537.36',
            
            # Firefox浏览器（Windows系统）
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0',
            
            # Safari浏览器（Mac系统）
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15',
            
            # Opera浏览器（Windows系统）
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 OPR/111.0.0.0',
            
            # 移动端浏览器
            'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (Linux; Android 14; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Mobile Safari/537.36'
        ]
        
        # 定义浏览器指纹模板，模拟真实浏览器的请求头
        # 请求头包含浏览器发送给服务器的各种信息
        self.browser_fingerprints = [
            {
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',  # 接受的内容类型
                'Accept-Encoding': 'gzip, deflate, br',  # 接受的编码方式
                'Accept-Language': 'zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2',  # 接受的语言
                'Connection': 'keep-alive',  # 保持连接
                'DNT': '1',  # Do Not Track，表示不希望被追踪
                'Upgrade-Insecure-Requests': '1',  # 升级不安全请求
                'Sec-Ch-Ua': '"Google Chrome";v="125", "Chromium";v="125", "Not?A_Brand";v="24"',  # 浏览器标识
                'Sec-Ch-Ua-Mobile': '?0',  # 是否移动端
                'Sec-Ch-Ua-Platform': '"Windows"',  # 操作系统平台
                'Sec-Fetch-Dest': 'document',  # 请求的目标类型
                'Sec-Fetch-Mode': 'navigate',  # 请求模式
                'Sec-Fetch-Site': 'none',  # 请求来源
                'Sec-Fetch-User': '?1',  # 是否由用户触发
                'Cache-Control': 'max-age=0',  # 缓存控制
                'TE': 'trailers'  # 传输编码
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
        
        # 定义Referer列表，模拟从不同来源访问
        # Referer告诉服务器用户是从哪个页面跳转过来的
        self.referers = [
            'https://www.baidu.com/',  # 百度搜索
            'https://www.google.com/',  # 谷歌搜索
            'https://blog.csdn.net/',  # CSDN博客主页
            'https://so.csdn.net/so/search?q=',  # CSDN搜索
            'https://www.bing.com/',  # 必应搜索
            'https://www.sogou.com/',  # 搜狗搜索
            'https://www.zhihu.com/',  # 知乎
            'https://segmentfault.com/',  # 思否
            'https://github.com/',  # GitHub
            'https://stackoverflow.com/'  # Stack Overflow
        ]
        
        # 代理IP池管理
        self.use_proxy = use_proxy  # 是否使用代理
        self.proxies_pool = []  # 代理IP池
        self.available_proxies = []  # 可用的代理IP
        
        # 如果需要使用代理且提供了代理文件，则加载代理IP
        if use_proxy and proxies_file:
            self.load_proxies_from_file(proxies_file)
    
    def load_proxies_from_file(self, file_path):
        """
        从文件加载代理IP列表
        
        参数说明：
            file_path: 代理IP文件路径，每行一个代理IP，格式：http://ip:port
        """
        try:
            # 打开文件并读取所有行
            with open(file_path, 'r', encoding='utf-8') as f:
                proxies = f.readlines()
            
            # 去除每行的空格和换行符，并过滤空行
            self.proxies_pool = [proxy.strip() for proxy in proxies if proxy.strip()]
            
            # 初始化可用代理IP池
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
        """
        获取随机会话对象
        
        返回：
            requests.Session: 新的会话对象
        """
        # 每次创建新的会话，避免cookie追踪
        return requests.Session()
    
    def get_random_headers(self, url):
        """
        生成随机请求头，模拟不同浏览器访问
        
        参数说明：
            url: 目标URL，用于生成相关的Referer
        
        返回：
            dict: 随机生成的请求头字典
        """
        # 随机选择一个浏览器指纹模板
        headers = random.choice(self.browser_fingerprints).copy()
        
        # 随机选择一个User-Agent
        headers['User-Agent'] = random.choice(self.user_agents)
        
        # 随机生成Referer
        referer = random.choice(self.referers)
        
        # 如果Referer是搜索引擎，添加随机关键词
        if referer.endswith('?q='):
            keywords = ['Python', 'Java', 'CSDN', 'Programming', 'Technology', 'Development', 'Crawler']
            referer += random.choice(keywords)
        
        headers['Referer'] = referer
        
        # 确保所有请求头的值都是ASCII字符，避免编码问题
        for key, value in headers.items():
            if isinstance(value, str):
                headers[key] = value.encode('ascii', 'ignore').decode('ascii')
        
        return headers
    
    def get_random_proxy(self):
        """
        从代理池中随机选择一个代理IP
        
        返回：
            dict or None: 代理配置字典，格式为 {'http': proxy, 'https': proxy}，如果没有可用代理则返回None
        """
        # 如果不使用代理或没有可用代理，返回None
        if not self.use_proxy or not self.available_proxies:
            return None
        
        # 随机选择一个代理IP
        proxy = random.choice(self.available_proxies)
        
        # 返回代理配置字典
        return {
            'http': proxy,
            'https': proxy
        }
    
    def extract_article_id(self, url):
        """
        从CSDN博客URL中提取文章ID
        
        参数说明：
            url: CSDN博客文章的完整URL
        
        返回：
            str or None: 文章ID，如果提取失败则返回None
        """
        # 使用正则表达式匹配文章ID
        # URL格式示例：https://blog.csdn.net/username/article/details/123456789
        pattern = r'/details/(\d+)'
        match = re.search(pattern, url)
        
        if match:
            return match.group(1)
        
        return None
    
    def get_blog_views(self, url):
        """
        获取CSDN博客的当前访问量
        
        参数说明：
            url: CSDN博客文章的完整URL
        
        返回：
            int or None: 当前访问量，如果获取失败则返回None
        """
        try:
            # 生成随机请求头
            headers = self.get_random_headers(url)
            
            # 发送GET请求获取页面内容
            response = requests.get(url, headers=headers, timeout=10, verify=False)
            
            # 检查响应状态码
            if response.status_code != 200:
                logger.warning(f"获取博客页面失败，状态码：{response.status_code}")
                return None
            
            # 获取HTML内容
            html_content = response.text
            
            # 定义多种可能的访问量字段模式
            patterns = [
                r'readCount\s*[:=]\s*(\d+)',  # readCount字段
                r'viewCount\s*[:=]\s*(\d+)',  # viewCount字段
                r'browseNum\s*[:=]\s*(\d+)',  # browseNum字段
                r'visitCount\s*[:=]\s*(\d+)',  # visitCount字段
                r'"readCount"\s*:\s*(\d+)',  # JSON格式的readCount
                r'"viewCount"\s*:\s*(\d+)',  # JSON格式的viewCount
                r'"browseNum"\s*:\s*(\d+)',  # JSON格式的browseNum
                r'"visitCount"\s*:\s*(\d+)',  # JSON格式的visitCount
                r'reads\s*:\s*(\d+)'  # reads字段
            ]
            
            # 尝试匹配所有模式
            for pattern in patterns:
                matches = re.findall(pattern, html_content)
                if matches:
                    logger.info(f"成功获取访问量：{matches[0]}")
                    return int(matches[0])
            
            logger.warning("无法从页面中提取访问量")
            return None
        except Exception as e:
            logger.error(f"获取访问量出错：{str(e)}")
            return None
    
    def visit_blog(self, url):
        """
        访问指定的CSDN博客URL
        
        参数说明：
            url: CSDN博客文章的完整URL
        
        返回：
            bool: 访问是否成功
        """
        # 进行多次重试，最多重试max_retries次
        for attempt in range(1, self.max_retries + 1):
            try:
                # 获取新的会话对象
                session = self.get_random_session()
                
                # 生成随机请求头
                headers = self.get_random_headers(url)
                
                # 获取随机代理（如果启用）
                proxy = self.get_random_proxy()
                
                # 记录访问信息
                proxy_info = f"使用代理: {proxy['http']}" if proxy else "使用本地IP"
                logger.debug(f"第 {attempt}/{self.max_retries} 次尝试访问: {url} | {proxy_info}")
                
                # 20%概率先访问CSDN主页，增加访问路径的真实性
                if random.random() < 0.2:
                    csdn_home_url = "https://blog.csdn.net/"
                    logger.debug(f"先访问CSDN主页: {csdn_home_url}")
                    session.get(
                        csdn_home_url, 
                        headers=self.get_random_headers(csdn_home_url), 
                        proxies=proxy,
                        timeout=10, 
                        verify=False
                    )
                    # 随机等待1-3秒
                    time.sleep(random.uniform(1, 3))
                
                # 记录开始时间，用于计算响应时间
                start_time = time.time()
                
                # 发送GET请求访问目标博客
                response = session.get(
                    url, 
                    headers=headers,
                    proxies=proxy,
                    allow_redirects=True,  # 允许重定向
                    timeout=20,  # 设置超时时间为20秒
                    verify=False  # 不验证SSL证书
                )
                
                # 计算响应时间
                response_time = time.time() - start_time
                
                # 检查响应状态码
                if response.status_code == 200:
                    logger.debug(f"成功访问: {url} | 状态码: {response.status_code} | {proxy_info} | 响应时间: {response_time:.2f}秒")
                    
                    # 模拟真实用户阅读行为，随机停留1-3秒
                    read_delay = random.uniform(1, 3)
                    logger.debug(f"模拟阅读行为，停留 {read_delay:.2f} 秒")
                    time.sleep(read_delay)
                    
                    # 30%概率模拟滚动页面
                    if random.random() < 0.3:
                        scroll_delay = random.uniform(0.5, 1.5)
                        logger.debug(f"模拟滚动页面，停留 {scroll_delay:.2f} 秒")
                        time.sleep(scroll_delay)
                    
                    # 10%概率模拟点击相关文章链接
                    if random.random() < 0.1:
                        try:
                            # 解析HTML页面
                            soup = BeautifulSoup(response.text, 'html.parser')
                            
                            # 查找相关文章链接
                            links = []
                            for a_tag in soup.find_all('a', href=True):
                                href = a_tag['href']
                                # 只查找CSDN内部的文章链接
                                if href.startswith('https://blog.csdn.net/') and 'article/details/' in href:
                                    links.append(href)
                                    break  # 只取第一个链接
                            
                            # 如果找到相关链接，模拟点击
                            if links:
                                random_link = links[0]
                                logger.debug(f"模拟点击相关文章: {random_link}")
                                # 使用新的会话模拟不同用户
                                new_session = self.get_random_session()
                                new_session.get(
                                    random_link, 
                                    headers=self.get_random_headers(random_link),
                                    proxies=self.get_random_proxy(),
                                    timeout=10, 
                                    verify=False
                                )
                                # 随机等待0.5-1.5秒
                                time.sleep(random.uniform(0.5, 1.5))
                        except Exception as e:
                            logger.debug(f"模拟点击相关文章失败：{str(e)}")
                    
                    return True
                
                # 处理不同的错误状态码
                elif response.status_code == 403:
                    # 403表示访问被拒绝，可能是IP被封禁
                    logger.warning(f"访问被拒绝(403): {url} | {proxy_info} | 可能IP被封禁")
                    self.base_delay *= 1.5  # 增加延迟时间
                    time.sleep(random.uniform(10, 20))  # 等待10-20秒
                    continue
                elif response.status_code == 429:
                    # 429表示请求过于频繁
                    logger.warning(f"请求过于频繁(429): {url} | {proxy_info} | 建议降低访问频率")
                    self.base_delay *= 2  # 延迟时间加倍
                    time.sleep(random.uniform(15, 30))  # 等待15-30秒
                    continue
                else:
                    # 其他错误状态码
                    logger.warning(f"访问失败: {url} | 状态码: {response.status_code} | {proxy_info}")
                    time.sleep(random.uniform(5, 10))  # 等待5-10秒
                    continue
            
            except requests.exceptions.Timeout:
                # 请求超时
                logger.error(f"访问超时: {url} | 尝试次数: {attempt}/{self.max_retries}")
                time.sleep(random.uniform(5, 15))  # 等待5-15秒
                continue
            except requests.exceptions.ConnectionError:
                # 连接错误
                logger.error(f"连接错误: {url} | 尝试次数: {attempt}/{self.max_retries}")
                time.sleep(random.uniform(10, 20))  # 等待10-20秒
                continue
            except Exception as e:
                # 其他异常
                logger.error(f"访问出错: {url} | 错误信息: {str(e)} | 尝试次数: {attempt}/{self.max_retries}")
                time.sleep(random.uniform(5, 15))  # 等待5-15秒
                continue
        
        # 所有重试都失败
        logger.error(f"所有 {self.max_retries} 次尝试都失败: {url}")
        return False
    
    def increase_views(self, url, count):
        """
        增加指定博客的访问量
        
        参数说明：
            url: CSDN博客文章的完整URL
            count: 要增加的访问量数量
        
        返回：
            int: 成功增加的访问量数量
        """
        logger.info(f"开始增加访问量 | 目标URL: {url} | 目标访问量: {count}")
        
        # 统计成功和失败的次数
        success_count = 0
        failed_count = 0
        
        # 使用tqdm显示进度条
        with tqdm(total=count, desc="访问进度", unit="次", ncols=100) as pbar:
            # 循环访问指定次数
            for i in range(1, count + 1):
                # 15%概率先访问CSDN主页
                if random.random() < 0.15:
                    csdn_home_url = "https://blog.csdn.net/"
                    logger.debug(f"模拟先访问CSDN主页: {csdn_home_url}")
                    self.visit_blog(csdn_home_url)
                    time.sleep(random.uniform(1, 3))
                
                # 访问目标博客
                if self.visit_blog(url):
                    success_count += 1
                    pbar.set_postfix(success=success_count, failed=failed_count)
                else:
                    failed_count += 1
                    pbar.set_postfix(success=success_count, failed=failed_count)
                
                # 更新进度条
                pbar.update(1)
                
                # 设置访问间隔，确保在8-15秒之间
                delay = random.uniform(8, 15)
                
                logger.debug(f"等待 {delay:.2f} 秒后进行下一次访问")
                time.sleep(delay)
                
                # 8%概率模拟用户关闭浏览器，重新开始会话
                if random.random() < 0.08:
                    logger.debug(f"模拟用户关闭浏览器，重新创建会话")
                    # 重新创建会话，模拟不同的浏览器实例
                    bot = CSDNViewsBot(use_proxy=self.use_proxy, proxies_file=None)
        
        # 重置基础延迟时间
        self.base_delay = 8
        
        # 输出统计信息
        logger.info(f"访问量增加完成 | 总尝试次数: {count} | 成功次数: {success_count} | 失败次数: {failed_count}")
        
        return success_count


def main():
    """
    主函数，处理用户输入并执行程序
    """
    # 打印程序标题和说明
    print("=" * 80)
    print("===== CSDN博客访问量增加工具 =====")
    print("注意：本工具仅用于学习和测试，请勿滥用！")
    print("频繁访问可能导致IP被封禁，请合理控制访问数量！")
    print("版本：4.0 | 优化版")
    print("作者邮箱：3057454077@qq.com")
    print("=" * 80)
    print()
    
    # 密码验证
    password = input("请输入使用密码: ").strip()
    if password != "3057":
        print("密码错误！程序将退出。")
        input("按任意键退出...")
        return
    print("密码验证通过！")
    print()
    
    try:
        # 创建命令行参数解析器
        parser = argparse.ArgumentParser(description='CSDN博客访问量增加工具')
        parser.add_argument('url', nargs='?', help='CSDN博客文章URL')
        parser.add_argument('count', nargs='?', type=int, help='要增加的访问量数量')
        parser.add_argument('--proxy', '-p', action='store_true', help='使用代理IP')
        parser.add_argument('--proxy-file', help='代理IP文件路径')
        
        # 解析命令行参数
        args = parser.parse_args()
        
        # 获取博客URL和访问量
        blog_url = args.url
        views_count = args.count
        
        # 如果命令行没有提供所有参数，使用交互式输入
        if not blog_url or not views_count:
            # 交互式输入博客URL
            blog_url = input("请输入CSDN博客文章URL: ").strip()
            
            # 交互式输入访问量
            views_count = input("请输入要增加的访问量数量: ").strip()
        else:
            # 显示从命令行获取的参数
            print(f"从命令行获取参数：")
            print(f"- 博客URL: {blog_url}")
            print(f"- 访问量: {views_count}")
            
            # 检查是否使用代理
            if args.proxy:
                print(f"- 使用代理IP: 是")
                if args.proxy_file:
                    print(f"- 代理文件: {args.proxy_file}")
        
        # 验证输入
        if not blog_url:
            print("错误：URL不能为空！")
            return
        
        # 检查URL是否为CSDN博客URL
        if not ("blog.csdn.net" in blog_url or "https://csdn.net" in blog_url):
            print("警告：输入的URL可能不是CSDN博客URL，程序仍将尝试执行")
        
        # 验证访问量是否为有效整数
        try:
            views_count = int(views_count)
            if views_count <= 0:
                print("错误：访问量数量必须大于0！")
                return
            elif views_count > 10000:
                print("警告：访问量数量过大，可能导致IP被封禁，建议控制在1000以内")
                # 如果不是通过命令行参数传递的，询问用户是否继续
                if len(sys.argv) < 3:
                    confirm = input("是否继续执行？(y/n): ").strip().lower()
                    if confirm != 'y':
                        print("程序已终止")
                        return
        except ValueError:
            print("错误：访问量数量必须是整数！")
            return
        
        # 询问是否使用代理IP（如果命令行没有指定）
        use_proxy = args.proxy
        proxies_file = args.proxy_file
        
        if not use_proxy and len(sys.argv) < 3:
            use_proxy_input = input("是否使用代理IP？(y/n，默认n): ").strip().lower()
            if use_proxy_input == 'y':
                use_proxy = True
                proxies_file = input("请输入代理IP文件路径（留空则不使用代理）: ").strip()
                if not proxies_file:
                    use_proxy = False
        
        # 创建爬虫实例
        bot = CSDNViewsBot(use_proxy=use_proxy, proxies_file=proxies_file)
        
        # 显示执行信息
        print()
        print("=" * 80)
        print(f"开始执行，将为博客 {blog_url} 增加 {views_count} 次访问")
        if use_proxy:
            print(f"使用代理IP访问，代理数量：{len(bot.proxies_pool)}")
        else:
            print("仅使用本地IP访问，可能会增加IP被封禁的风险")
        print("=" * 80)
        
        # 显示进度条说明
        print("进度条说明：")
        print("- 左侧：当前完成进度")
        print("- 右侧：success=成功次数, failed=失败次数")
        
        # 计算预计时间（基于8-15秒的平均延迟11.5秒）
        avg_delay = 11.5
        estimated_time = round(views_count * avg_delay / 60, 1)
        print(f"- 预计时间：约{estimated_time}分钟")
        print("=" * 80)
        
        # 执行访问量增加
        success_count = bot.increase_views(blog_url, views_count)
        
        # 输出执行结果
        print()
        print("=" * 80)
        print(f"执行完成！")
        print(f"总尝试次数: {views_count}")
        print(f"成功次数: {success_count}")
        print(f"失败次数: {views_count - success_count}")
        print(f"成功率: {round(success_count / views_count * 100, 2)}%")
        print("=" * 80)
        
        # 失败原因分析
        failed_count = views_count - success_count
        if failed_count > views_count * 0.3:
            print()
            print("===== 失败原因分析 =====")
            print(f"失败率较高（{round(failed_count / views_count * 100, 2)}%），可能的原因：")
            print("1. 目标博客URL不正确或博客已被删除")
            print("2. 网络连接不稳定")
            print("3. CSDN服务器限制了访问频率")
            print("4. 脚本被CSDN识别为爬虫")
            print()
            print("建议：")
            print("- 检查博客URL是否正确")
            print("- 减少访问量数量")
            print("- 增加访问间隔时间")
            print("- 使用代理IP分散访问来源")
        
        # 访问量显示延迟提示
        print()
        print("===== 重要提示 =====")
        print("访问量可能需要几分钟后才会在CSDN后台完全显示")
        print("请耐心等待，不要重复执行")
        print()
        
        input("按任意键退出...")
    
    except KeyboardInterrupt:
        # 用户按Ctrl+C中断程序
        print()
        print()
        print("程序已被用户中断")
        input("按任意键退出...")
    except Exception as e:
        # 程序执行过程中出现异常
        print()
        print()
        print(f"程序执行出错：{str(e)}")
        import traceback
        traceback.print_exc()
        input("按任意键退出...")


if __name__ == "__main__":
    # 如果直接运行此脚本，则执行main函数
    main()
