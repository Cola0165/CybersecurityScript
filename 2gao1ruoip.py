import pandas as pd

# 读取Excel文件
file_path = r"C:\Users\Zxk\Downloads\资产仓库端口 (1).xlsx"
df = pd.read_excel(file_path)

print(f"原始行数: {len(df)}")

# ============ 最开始根据D列、E列、F列去重 ============
df = df.drop_duplicates(subset=['对应ip', '开启端口', '开启服务'], keep='first')
print(f"D/E/F列去重后: {len(df)}")

# F列是第6列（索引5）
f_col_name = df.columns[5]

# ============ 处理逻辑：标准化http/https/onvif/ssl ============
def update_f_column(value):
    if pd.isna(value):
        return value
    value_str = str(value).lower()
    if 'https' in value_str or 'ssl' in value_str:
        return 'https'
    if 'http' in value_str and 'https' not in value_str or 'onvif' in value_str:
        return 'http'
    return value

df[f_col_name] = df[f_col_name].apply(update_f_column)

# ============ Sheet2: F列包含http的拼接URL ============
def create_url_from_f(row):
    f_val = str(row.iloc[5]) if pd.notna(row.iloc[5]) else ''
    d_val = str(row.iloc[3]) if pd.notna(row.iloc[3]) else ''
    e_val = str(row.iloc[4]) if pd.notna(row.iloc[4]) else ''
    if 'http' in f_val.lower():
        return f"{f_val}://{d_val}:{e_val}"
    return ''

df_sheet2 = df[df.apply(lambda row: 'http' in str(row.iloc[5]).lower() if pd.notna(row.iloc[5]) else False, axis=1)].copy()
df_sheet2['URL'] = df_sheet2.apply(create_url_from_f, axis=1)

# ============ Sheet3: F列不包含http，根据E列端口拼接URL ============
def create_url_from_e(row):
    f_val = str(row.iloc[5]) if pd.notna(row.iloc[5]) else ''
    d_val = str(row.iloc[3]) if pd.notna(row.iloc[3]) else ''
    e_val = str(row.iloc[4]) if pd.notna(row.iloc[4]) else ''
    if 'http' not in f_val.lower():
        if '443' in e_val:
            return f"https://{d_val}:{e_val}"
        else:
            return f"http://{d_val}:{e_val}"
    return ''

df_sheet3 = df[df.apply(lambda row: 'http' not in str(row.iloc[5]).lower() if pd.notna(row.iloc[5]) else False, axis=1)].copy()
df_sheet3['URL'] = df_sheet3.apply(create_url_from_e, axis=1)

# ============ Sheet4: Sheet2+Sheet3的URL协议反转 ============
def reverse_protocol(url):
    if pd.isna(url) or url == '':
        return ''
    if url.startswith('https://'):
        return 'http://' + url[8:]
    elif url.startswith('http://'):
        return 'https://' + url[7:]
    return url

all_urls = pd.concat([df_sheet2[['URL']], df_sheet3[['URL']]], ignore_index=True)
df_sheet4 = all_urls.copy()
df_sheet4['URL'] = df_sheet4['URL'].apply(reverse_protocol)

# ============ Sheet3合并Sheet4后去重 ============
df_sheet3_combined = pd.concat([df_sheet3[['URL']], df_sheet4[['URL']]], ignore_index=True)
df_sheet3_combined = df_sheet3_combined.drop_duplicates(subset=['URL'], keep='first')

# ============ Sheet2去重 ============
df_sheet2_dedup = df_sheet2[['URL']].drop_duplicates(subset=['URL'], keep='first')

# ============ 保存到Excel多个Sheet ============
output_path = r"C:\Users\Zxk\Downloads\资产仓库端口_modified.xlsx"
with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
    df['URL'] = df.apply(create_url_from_f, axis=1)
    df.to_excel(writer, sheet_name='Sheet1', index=False)
    df_sheet2_dedup.to_excel(writer, sheet_name='Sheet2', index=False)
    df_sheet3_combined.to_excel(writer, sheet_name='Sheet3', index=False)
    df_sheet4.to_excel(writer, sheet_name='Sheet4', index=False)

print(f"处理完成，已保存到: {output_path}")
print(f"Sheet1: {len(df)} 条记录")
print(f"Sheet2: {len(df_sheet2_dedup)} 条记录")
print(f"Sheet3: {len(df_sheet3_combined)} 条记录")
print(f"Sheet4: {len(df_sheet4)} 条记录")