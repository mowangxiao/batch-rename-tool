#!/usr/bin/env python3
"""
文件批量重命名工具 (Batch Rename Tool)
版本：v1.0.0
作者：欧哥
许可证：MIT

功能：批量重命名文件，支持前缀、后缀、文本替换、序号添加
"""

import os
import argparse
from pathlib import Path
from datetime import datetime


def batch_rename(directory, pattern=None, replacement='', prefix='', suffix='', 
                 start_num=1, add_date=False):
    """
    批量重命名文件
    
    参数:
        directory (str): 目标目录路径
        pattern (str, optional): 要替换的文本模式
        replacement (str, optional): 替换为的文本
        prefix (str, optional): 文件名前缀
        suffix (str, optional): 文件名后缀
        start_num (int, optional): 起始序号
        add_date (bool, optional): 是否添加日期前缀
    
    返回:
        int: 成功处理的文件数量
    """
    dir_path = Path(directory)
    
    # 验证目录
    if not dir_path.exists():
        print(f"❌ 错误：目录不存在 - {directory}")
        return 0
    
    if not dir_path.is_dir():
        print(f"❌ 错误：路径不是目录 - {directory}")
        return 0
    
    # 获取文件列表（排除隐藏文件和子目录）
    files = [f for f in dir_path.iterdir() if f.is_file() and not f.name.startswith('.')]
    
    if not files:
        print("⚠️  警告：目录为空")
        return 0
    
    print(f"📁 目录：{dir_path.absolute()}")
    print(f"📄 找到 {len(files)} 个文件\n")
    print("=" * 60)
    
    success_count = 0
    skipped_count = 0
    
    for i, file in enumerate(files, start=start_num):
        try:
            # 构建新文件名
            stem = file.stem  # 不含扩展名的文件名
            suffix_ext = file.suffix  # 文件扩展名
            
            new_name = stem
            
            # 1. 文本替换
            if pattern:
                new_name = new_name.replace(pattern, replacement)
            
            # 2. 添加日期前缀
            if add_date:
                date_str = datetime.now().strftime('%Y%m%d')
                new_name = f"{date_str}_{new_name}"
            
            # 3. 添加自定义前缀/后缀
            new_name = f"{prefix}{new_name}{suffix}"
            
            # 4. 添加序号
            new_name = f"{i:03d}_{new_name}"
            
            # 5. 恢复扩展名
            new_name = f"{new_name}{suffix_ext}"
            
            new_path = dir_path / new_name
            
            # 检查是否会覆盖现有文件
            if new_path.exists() and new_path != file:
                print(f"⚠️  跳过：{file.name}")
                print(f"   原因：目标文件名已存在 - {new_name}")
                skipped_count += 1
                continue
            
            # 执行重命名
            if file.name != new_name:
                file.rename(new_path)
                print(f"✅ {file.name}")
                print(f"   → {new_name}")
                success_count += 1
            else:
                print(f"⏭️  无变化：{file.name}")
                success_count += 1
                
        except Exception as e:
            print(f"❌ 失败：{file.name}")
            print(f"   错误：{str(e)}")
            skipped_count += 1
    
    # 打印统计
    print("\n" + "=" * 60)
    print(f"📊 统计结果:")
    print(f"   ✅ 成功：{success_count} 个文件")
    print(f"   ⚠️  跳过：{skipped_count} 个文件")
    print(f"   📁 总计：{len(files)} 个文件")
    
    return success_count


def preview_rename(directory, pattern=None, replacement='', prefix='', suffix='', 
                   start_num=1, add_date=False):
    """
    预览重命名效果（不实际执行）
    """
    dir_path = Path(directory)
    
    if not dir_path.exists():
        print(f"❌ 错误：目录不存在 - {directory}")
        return
    
    files = [f for f in dir_path.iterdir() if f.is_file() and not f.name.startswith('.')]
    
    if not files:
        print("⚠️  警告：目录为空")
        return
    
    print(f"🔍 预览模式 - 目录：{dir_path.absolute()}\n")
    print("=" * 80)
    print(f"{'原文件名':<40} → {'新文件名':<40}")
    print("=" * 80)
    
    for i, file in enumerate(files, start=start_num):
        stem = file.stem
        suffix_ext = file.suffix
        new_name = stem
        
        if pattern:
            new_name = new_name.replace(pattern, replacement)
        
        if add_date:
            date_str = datetime.now().strftime('%Y%m%d')
            new_name = f"{date_str}_{new_name}"
        
        new_name = f"{prefix}{new_name}{suffix}"
        new_name = f"{i:03d}_{new_name}{suffix_ext}"
        
        old_display = file.name[:38] + '..' if len(file.name) > 40 else file.name
        new_display = new_name[:38] + '..' if len(new_name) > 40 else new_name
        
        print(f"{old_display:<40} → {new_display:<40}")
    
    print("=" * 80)
    print(f"💡 提示：确认无误后，移除 --preview 参数执行实际重命名")


def main():
    """主函数 - 命令行入口"""
    parser = argparse.ArgumentParser(
        description='📝 文件批量重命名工具 v1.0.0',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 基本用法 - 添加序号
  python batch_rename.py ./photos
  
  # 添加前缀
  python batch_rename.py ./docs --prefix "报告_"
  
  # 替换文本
  python batch_rename.py ./images -p "旧版" -r "新版"
  
  # 添加日期前缀
  python batch_rename.py ./backup --date
  
  # 预览效果（不执行）
  python batch_rename.py ./test --preview
  
  # 组合使用
  python batch_rename.py ./files -p "temp" -r "" --prefix "2026_" --start-num 100
        '''
    )
    
    # 位置参数
    parser.add_argument('directory', help='目标目录路径')
    
    # 可选参数
    parser.add_argument('-p', '--pattern', help='要替换的文本模式')
    parser.add_argument('-r', '--replacement', default='', help='替换为的文本（默认：空）')
    parser.add_argument('--prefix', default='', help='文件名前缀')
    parser.add_argument('--suffix', default='', help='文件名后缀')
    parser.add_argument('-n', '--start-num', type=int, default=1, help='起始序号（默认：1）')
    parser.add_argument('-d', '--date', action='store_true', help='添加日期前缀 (YYYYMMDD)')
    parser.add_argument('--preview', action='store_true', help='预览模式（不执行实际重命名）')
    
    args = parser.parse_args()
    
    # 执行
    if args.preview:
        preview_rename(
            args.directory,
            pattern=args.pattern,
            replacement=args.replacement,
            prefix=args.prefix,
            suffix=args.suffix,
            start_num=args.start_num,
            add_date=args.date
        )
    else:
        print("🚀 开始批量重命名...\n")
        success_count = batch_rename(
            args.directory,
            pattern=args.pattern,
            replacement=args.replacement,
            prefix=args.prefix,
            suffix=args.suffix,
            start_num=args.start_num,
            add_date=args.date
        )
        
        if success_count > 0:
            print(f"\n🎉 重命名完成！")
        else:
            print(f"\n⚠️  没有文件被重命名")


if __name__ == '__main__':
    main()
