import pandas as pd
import glob
import os
from openpyxl import load_workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.utils import get_column_letter
from copy import copy

# 获取三高一弱目录下所有xlsx文件
xlsx_files = glob.glob('三高一弱/*.xlsx')
xlsx_files = [f for f in xlsx_files if not f.endswith('.py') and not f.startswith('~$')]

print(f'找到 {len(xlsx_files)} 个Excel文件需要处理')

# 需要删除的列名
drop_cols = ['CNVD', '业务系统名称', '资产名称', '所属网络', '资产重要性', '资产负责人', '涉事地址','单位/部门负责人']

def process(df, name):
    """处理单个DataFrame"""
    # 创建完全独立的副本，避免修改原始数据
    df = df.copy()
    
    # 不进行ffill填充，保持空值
    before = len(df)
    
    # 检查紧急+高危的行数
    urgent_high_count = len(df[df['风险等级'].astype(str).str.strip().isin(['紧急', '高危'])])
    
    # 如果紧急+高危的行数小于等于0，则保留中危；否则只保留紧急和高危
    if urgent_high_count <= 0:
        # 保留紧急、高危和中危
        df = df.loc[df['风险等级'].astype(str).str.strip().isin(['紧急', '高危', '中危']), :]
    else:
        # 只保留紧急和高危
        df = df.loc[df['风险等级'].astype(str).str.strip().isin(['紧急', '高危']), :]
    
    print(f'{name} 过滤: {before} -> {len(df)} (紧急+高危: {urgent_high_count})')
    
    # 添加序号列
    df.loc[:, '序号'] = range(1, len(df) + 1)
    
    # 删除指定列
    df = df.drop(columns=[c for c in drop_cols if c in df.columns], errors='ignore')
    
    return df

def create_sheet_with_style(wb, sheet_name, df_data, original_sheet):
    """创建带有样式的sheet"""
    # 删除旧sheet并创建新sheet
    if sheet_name in wb.sheetnames:
        del wb[sheet_name]
    new_sheet = wb.create_sheet(sheet_name)
    
    # 复制表头样式
    for col in range(1, len(df_data.columns) + 1):
        source_cell = original_sheet.cell(1, col)
        target_cell = new_sheet.cell(1, col)
        target_cell.font = copy(source_cell.font)
        target_cell.fill = copy(source_cell.fill)
        target_cell.border = copy(source_cell.border)
        target_cell.alignment = copy(source_cell.alignment)
        target_cell.value = df_data.columns[col-1]
        
        # 设置列宽为12.38
        new_sheet.column_dimensions[get_column_letter(col)].width = 12.38
    
    # 写入数据并设置行高
    for r_idx, row in enumerate(dataframe_to_rows(df_data, index=False, header=False), 2):
        for c_idx, value in enumerate(row, 1):
            target_cell = new_sheet.cell(r_idx, c_idx)
            target_cell.value = value
        # 设置数据行高为15.75
        new_sheet.row_dimensions[r_idx].height = 15.75

# 处理每个Excel文件
for filepath in xlsx_files:
    print(f'\n处理文件: {filepath}')
    try:
        # 直接读取原始数据，不修改原始文件
        df_host = pd.read_excel(filepath, sheet_name='主机资产漏洞')
        df_web = pd.read_excel(filepath, sheet_name='web资产漏洞')
        
        # 处理数据
        df_host = process(df_host, '主机资产漏洞')
        df_web = process(df_web, 'web资产漏洞')
        
        # 重命名文件为"Excel报告-原有文件名-1季度扫描202602"
        original_filename = os.path.basename(filepath)
        filename_without_ext = os.path.splitext(original_filename)[0]
        processed_filename = f'Excel报告-{filename_without_ext}-2季度扫描202605.xlsx'
        processed_filepath = os.path.join(os.path.dirname(filepath), processed_filename)
        
        # 写出并保留原有样式
        # 读取原始工作簿以保留样式（不修改原始文件）
        wb = load_workbook(filepath)
        
        # 处理所有sheet
        sheet_configs = [
            ('主机资产漏洞', df_host, '主机资产漏洞'),
            ('web资产漏洞', df_web, 'web资产漏洞')
        ]
        
        for sheet_name, df_data, original_sheet_name in sheet_configs:
            if original_sheet_name in wb.sheetnames:
                original_sheet = wb[original_sheet_name]
                create_sheet_with_style(wb, sheet_name, df_data, original_sheet)
        
        # 删除综述信息 sheet
        if '综述信息' in wb.sheetnames:
            del wb['综述信息']
        
        # 保存到新文件
        wb.save(processed_filepath)
        
        print(f'  处理完成: 主机 {len(df_host)} 行, web {len(df_web)} 行')
        print(f'  保存为: {processed_filepath}')
        
    except Exception as e:
        print(f'  处理文件 {filepath} 时出错: {e}')
        import traceback
        traceback.print_exc()

print('\n所有文件处理完成！')