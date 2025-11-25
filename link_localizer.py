#!/usr/bin/env python3
"""
将HTML文件中的外部链接转换为本地相对路径链接
使整个文件夹可以作为独立的离线网站使用
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple
from bs4 import BeautifulSoup
from urllib.parse import urlparse, unquote


class LinkLocalizer:
    """将HTML文件中的链接本地化"""
    
    def __init__(self, html_dir: Path):
        """
        初始化链接本地化器
        
        Args:
            html_dir: HTML文件所在目录
        """
        self.html_dir = Path(html_dir)
        self.url_to_file_map: Dict[str, Path] = {}
        
    def build_url_map(self) -> Dict[str, Path]:
        """
        构建URL到文件路径的映射
        
        Returns:
            URL到文件路径的字典
        """
        print(f"扫描目录: {self.html_dir}")
        
        html_files = list(self.html_dir.glob('*.html'))
        print(f"找到 {len(html_files)} 个HTML文件\n")
        
        for html_file in html_files:
            try:
                with open(html_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 从metadata中提取原始URL
                url = self._extract_original_url(content)
                
                if url:
                    # 清理URL（移除查询参数中的refer等）
                    clean_url = self._clean_url(url)
                    self.url_to_file_map[clean_url] = html_file
                    print(f"✓ {html_file.name}")
                    print(f"  URL: {clean_url}")
                else:
                    print(f"⚠ {html_file.name} - 未找到原始URL")
                    
            except Exception as e:
                print(f"✗ {html_file.name} - 错误: {str(e)}")
        
        print(f"\n总共映射了 {len(self.url_to_file_map)} 个URL")
        return self.url_to_file_map
    
    def _extract_original_url(self, html_content: str) -> str:
        """
        从HTML内容中提取原始URL
        
        Args:
            html_content: HTML内容
            
        Returns:
            原始URL或空字符串
        """
        # 方法1: 从metadata div中提取
        match = re.search(r'<strong>原始URL:</strong>\s*<a[^>]*href="([^"]+)"', html_content)
        if match:
            return match.group(1)
        
        # 方法2: 从注释中提取
        match = re.search(r'<!-- Source URL: ([^\s]+) -->', html_content)
        if match:
            return match.group(1)
        
        return ""
    
    def _clean_url(self, url: str) -> str:
        """
        清理URL，移除查询参数和www前缀
        
        Args:
            url: 原始URL
            
        Returns:
            清理后的URL
        """
        # 移除refer等查询参数，只保留主URL
        if '?' in url:
            base_url = url.split('?')[0]
        else:
            base_url = url
        
        # 统一处理www前缀
        base_url = base_url.replace('https://www.xiaobot.net/', 'https://xiaobot.net/')
        base_url = base_url.replace('http://www.xiaobot.net/', 'http://xiaobot.net/')
        
        return base_url
    
    def _get_relative_path(self, from_file: Path, to_file: Path) -> str:
        """
        计算从一个文件到另一个文件的相对路径
        
        Args:
            from_file: 源文件
            to_file: 目标文件
            
        Returns:
            相对路径
        """
        try:
            # 如果在同一目录，直接返回文件名
            if from_file.parent == to_file.parent:
                return to_file.name
            
            # 计算相对路径
            rel_path = os.path.relpath(to_file, from_file.parent)
            return rel_path
        except Exception:
            # 如果计算失败，返回文件名
            return to_file.name
    
    def localize_links(self, html_file: Path) -> Tuple[int, int]:
        """
        将HTML文件中的链接本地化
        
        Args:
            html_file: HTML文件路径
            
        Returns:
            (转换的链接数, 总链接数)
        """
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            soup = BeautifulSoup(content, 'html.parser')
            
            total_links = 0
            converted_links = 0
            
            # 处理所有<a>标签
            for link in soup.find_all('a', href=True):
                href = link['href']
                total_links += 1
                
                # 跳过锚点链接和已经是相对路径的链接
                if href.startswith('#') or not href.startswith('http'):
                    continue
                
                # 清理URL
                clean_href = self._clean_url(href)
                
                # 检查是否在映射中
                if clean_href in self.url_to_file_map:
                    target_file = self.url_to_file_map[clean_href]
                    
                    # 计算相对路径
                    rel_path = self._get_relative_path(html_file, target_file)
                    
                    # 更新链接
                    link['href'] = rel_path
                    converted_links += 1
            
            # 保存修改后的HTML
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(str(soup))
            
            return converted_links, total_links
            
        except Exception as e:
            print(f"  ✗ 处理失败: {str(e)}")
            return 0, 0
    
    def process_all_files(self):
        """处理所有HTML文件"""
        print("\n" + "="*70)
        print("开始本地化链接")
        print("="*70 + "\n")
        
        html_files = list(self.html_dir.glob('*.html'))
        total_converted = 0
        total_links = 0
        
        for html_file in html_files:
            print(f"处理: {html_file.name}")
            converted, total = self.localize_links(html_file)
            
            if total > 0:
                print(f"  ✓ 转换了 {converted}/{total} 个链接")
                total_converted += converted
                total_links += total
            else:
                print(f"  - 没有找到链接")
        
        print("\n" + "="*70)
        print(f"完成！总共转换了 {total_converted}/{total_links} 个链接")
        print("="*70)


def main():
    """主函数"""
    import sys
    
    # 获取HTML目录
    if len(sys.argv) > 1:
        html_dir = Path(sys.argv[1])
    else:
        html_dir = Path('output/html')
    
    if not html_dir.exists():
        print(f"错误: 目录不存在: {html_dir}")
        sys.exit(1)
    
    if not html_dir.is_dir():
        print(f"错误: 不是目录: {html_dir}")
        sys.exit(1)
    
    print("="*70)
    print("HTML链接本地化工具")
    print("="*70)
    print(f"\n目标目录: {html_dir.absolute()}\n")
    
    # 确认操作
    response = input("是否继续? 这将修改HTML文件中的链接 (y/n): ").strip().lower()
    if response != 'y':
        print("已取消")
        sys.exit(0)
    
    print()
    
    # 创建本地化器
    localizer = LinkLocalizer(html_dir)
    
    # 步骤1: 构建URL映射
    print("步骤 1/2: 构建URL到文件的映射")
    print("-"*70)
    localizer.build_url_map()
    
    # 步骤2: 本地化链接
    print("\n步骤 2/2: 本地化链接")
    print("-"*70)
    localizer.process_all_files()
    
    print("\n✓ 所有文件已处理完成！")
    print("\n提示:")
    print("  - 现在可以将整个文件夹移动到任何位置")
    print("  - 文件夹内的链接将继续正常工作")
    print("  - 可以离线浏览整个网站")


if __name__ == '__main__':
    main()
