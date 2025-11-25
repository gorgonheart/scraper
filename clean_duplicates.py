#!/usr/bin/env python3
"""清理重复的爬取文件（带_1, _2等后缀的文件）"""

import os
from pathlib import Path

def find_duplicate_files(directory, extensions):
    """查找重复文件（带数字后缀的）"""
    duplicates = []
    for ext in extensions:
        pattern = f"*_[0-9]{ext}"
        for file in Path(directory).glob(pattern):
            duplicates.append(file)
    return sorted(duplicates)

def main():
    # 定义要清理的目录和扩展名
    directories = {
        'output/html': ['.html'],
        'output/links': ['.csv'],
        'output/pdf': ['.pdf'],
        'output/word': ['.docx']
    }
    
    all_duplicates = []
    
    # 查找所有重复文件
    for directory, extensions in directories.items():
        if Path(directory).exists():
            duplicates = find_duplicate_files(directory, extensions)
            all_duplicates.extend(duplicates)
            if duplicates:
                print(f"\n在 {directory} 中找到 {len(duplicates)} 个重复文件:")
                for file in duplicates:
                    print(f"  - {file.name}")
    
    if not all_duplicates:
        print("\n✓ 没有找到重复文件")
        return
    
    # 询问用户确认
    print(f"\n总共找到 {len(all_duplicates)} 个重复文件")
    response = input("\n是否删除这些文件? (y/n): ").strip().lower()
    
    if response == 'y':
        deleted_count = 0
        for file in all_duplicates:
            try:
                file.unlink()
                deleted_count += 1
                print(f"✓ 已删除: {file}")
            except Exception as e:
                print(f"✗ 删除失败 {file}: {e}")
        
        print(f"\n✓ 成功删除 {deleted_count} 个文件")
    else:
        print("\n取消删除操作")

if __name__ == '__main__':
    main()
