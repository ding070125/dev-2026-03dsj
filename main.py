import os
import pandas as pd
import json

# --- 配置区域 ---
INPUT_DIR = "data"
OUTPUT_DIR = "output"

# 数据文件路径
RAW_DATA_PATH = os.path.join(INPUT_DIR, "online_retail_II.csv")
CLEANED_DATA_PATH = os.path.join(OUTPUT_DIR, "cleaned_retail.csv")
SUMMARY_JSON_PATH = os.path.join(OUTPUT_DIR, "summary.json")
SUMMARY_TXT_PATH = os.path.join(OUTPUT_DIR, "summary.txt")

def calculate_deleted_count(df, clean_func, desc):
    """
    通用清洗统计函数（消除重复代码）
    :param df: 待清洗的DataFrame
    :param clean_func: 清洗操作的函数/逻辑
    :param desc: 清洗步骤描述（用于打印）
    :return: 清洗后的df、删除的记录数
    """
    before = len(df)
    df_cleaned = clean_func(df)
    after = len(df_cleaned)
    deleted_count = before - after
    print(f"   - {desc}: {deleted_count} 条")
    return df_cleaned, deleted_count

def main():
    print("🚀 正在启动电商数据清洗任务...")
    
    # 检查输入文件是否存在
    if not os.path.exists(RAW_DATA_PATH):
        print(f"❌ 错误：未找到数据文件 '{RAW_DATA_PATH}'")
        print("请确保已将 online_retail_II.csv 文件放入 data/ 目录。")
        return

    # 确保输出目录存在
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    try:
        # --- 步骤 1: 读取数据 ---
        print(f"🔄 正在读取数据: {RAW_DATA_PATH}...")
        df = pd.read_csv(RAW_DATA_PATH, encoding="latin1")
        original_rows = len(df)
        print(f"✅ 数据加载成功，原始行数: {original_rows}")

        # --- 步骤 2: 查看原始日期格式 ---
        print("\n🔍 分析原始 InvoiceDate 格式...")
        print("原始日期格式样本:")
        print(df['InvoiceDate'].head(5))
        print("💡 分析结论: 原始日期格式为 MM/DD/YYYY，不需要 dayfirst=True 参数")

        # --- 步骤 3: 数据清洗（用通用函数消除重复）---
        print("\n🧹 开始执行清洗规则...")
        
        # 3.1 删除重复记录
        df, dup_count = calculate_deleted_count(
            df, 
            lambda x: x.drop_duplicates(), 
            "删除重复记录"
        )

        # 3.2 删除 Customer ID 为空的记录
        df, null_cid_count = calculate_deleted_count(
            df, 
            lambda x: x.dropna(subset=["Customer ID"]), 
            "删除空客户ID记录"
        )

        # 3.3 删除 Quantity <= 0 的记录
        df, invalid_qty_count = calculate_deleted_count(
            df, 
            lambda x: x[x["Quantity"] > 0], 
            "删除无效数量记录 (Quantity <= 0)"
        )

        # 3.4 删除 Price <= 0 的记录
        df, invalid_price_count = calculate_deleted_count(
            df, 
            lambda x: x[x["Price"] > 0], 
            "删除无效价格记录 (Price <= 0)"
        )

        # 3.5 转换 InvoiceDate 格式 + 清理无效日期
        print("\n📅 转换 InvoiceDate 格式...")
        # 先转换日期
        df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"], errors="coerce")
        # 再用通用函数统计无效日期删除数
        df, invalid_date_count = calculate_deleted_count(
            df, 
            lambda x: x.dropna(subset=["InvoiceDate"]), 
            "删除无效日期记录"
        )

        # --- 步骤 4: 导出结果 ---
        cleaned_rows = len(df)
        df.to_csv(CLEANED_DATA_PATH, index=False, encoding="utf-8")
        print(f"\n✅ 清洗完成，最终行数: {cleaned_rows}")
        print(f"📤 清洗后数据已导出: {CLEANED_DATA_PATH}")

        # --- 步骤 5: 生成统计报告 ---
        summary = {
            "原始数据总行数": original_rows,
            "删除重复记录数": dup_count,
            "删除空CustomerID数": null_cid_count,
            "删除无效数量(Quantity<=0)数": invalid_qty_count,
            "删除无效价格(Price<=0)数": invalid_price_count,
            "删除无效日期数": invalid_date_count,
            "清洗后数据总行数": cleaned_rows
        }
        
        # 保存为 JSON
        with open(SUMMARY_JSON_PATH, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=4)
        
        # 保存为 TXT
        with open(SUMMARY_TXT_PATH, 'w', encoding='utf-8') as f:
            f.write("电商零售数据清洗统计报告\n")
            f.write("="*30 + "\n")
            for key, value in summary.items():
                f.write(f"{key}: {value}\n")
        
        print(f"\n📋 统计报告已保存至:\n  - {SUMMARY_JSON_PATH}\n  - {SUMMARY_TXT_PATH}")
        
        # 打印统计摘要
        print("\n📊 清洗统计摘要:")
        for key, value in summary.items():
            print(f"  {key}: {value}")
        
        print("\n🎉 任务执行完毕！")

    except Exception as e:
        print(f"\n❌ 程序运行发生错误: {e}")

if __name__ == "__main__":
    main()