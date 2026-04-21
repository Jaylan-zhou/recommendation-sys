"""
数据清洗脚本：将原始CSV岗位数据转换为结构化JSON

输入：数据分析.csv, only_yun_wei.csv（GB18030编码，无表头）
输出：data/cleaned_jobs.json（UTF-8编码，结构化JSON数组）

清洗规则：
1. 过滤无JD或JD过短（<30字）的记录
2. 按(岗位名+公司)去重，保留首次出现的记录
3. 解析标签字段，提取地点/经验/学历/招聘人数
4. 清理 \\xa0 等空白字符
5. 为每条记录添加 category 字段标识岗位方向
"""

import csv
import ast
import json
import re
import os
from typing import Dict, List, Optional

CSV_FILES = {
    "数据分析.csv": "数据分析",
    "only_yun_wei.csv": "运维",
}

MIN_JD_LENGTH = 30


def parse_list_field(raw: str) -> List[str]:
    """将 CSV 中的 Python 列表字符串解析为 list，失败返回空列表。"""
    if not raw or raw.strip() in ("", "[]"):
        return []
    try:
        items = ast.literal_eval(raw)
        if isinstance(items, list):
            return [s.replace("\xa0", " ").strip() for s in items]
        return [str(items)]
    except Exception:
        return []


def parse_tags(tags: List[str]) -> Dict:
    """
    从标签列表提取结构化信息。
    典型格式: ['上海-杨浦区', '3-4年经验', '本科', '招1人', '07-08发布']
    """
    result = {"experience": "", "education": "", "headcount": ""}
    for tag in tags:
        if "经验" in tag or tag == "无需经验":
            result["experience"] = tag
        elif tag in ("大专", "本科", "硕士", "博士", "中专", "高中", "初中及以下", "学历不限", "硕士及以上"):
            result["education"] = tag
        elif "招" in tag and "人" in tag:
            result["headcount"] = tag
    return result


def clean_jd(raw_jd: str) -> str:
    """将 JD 列表字段拼接为纯文本，清理多余空白。"""
    items = parse_list_field(raw_jd)
    text = " ".join(items)
    # 将多个空白(空格、\xa0)压缩为单个空格
    text = re.sub(r"[\s\xa0]+", " ", text).strip()
    return text


def clean_row(row: List[str], category: str) -> Optional[Dict]:
    """将一行 CSV 转换为结构化字典，不符合条件的返回 None。"""
    if len(row) < 10:
        return None

    job_title = row[0].strip()
    company = row[1].strip()
    location = row[2].strip()
    salary = row[3].strip()
    tags_raw = row[5]
    company_type_raw = row[6]
    company_size_raw = row[7]
    industry_raw = row[8]
    jd_raw = row[9]

    # 清洗 JD
    jd_text = clean_jd(jd_raw)
    if len(jd_text) < MIN_JD_LENGTH:
        return None

    # 解析标签
    tags = parse_list_field(tags_raw)
    tag_info = parse_tags(tags)

    company_type = parse_list_field(company_type_raw)
    company_size = parse_list_field(company_size_raw)
    industry = parse_list_field(industry_raw)

    return {
        "job_title": job_title,
        "company": company,
        "location": location,
        "salary": salary,
        "experience": tag_info["experience"],
        "education": tag_info["education"],
        "headcount": tag_info["headcount"],
        "company_type": company_type[0] if company_type else "",
        "company_size": company_size[0] if company_size else "",
        "industry": ", ".join(industry),
        "job_description": jd_text,
        "category": category,
    }


def main():
    all_records = []
    stats = {}

    for csv_file, category in CSV_FILES.items():
        if not os.path.exists(csv_file):
            print(f"[跳过] 文件不存在: {csv_file}")
            continue

        with open(csv_file, "r", encoding="gb18030") as f:
            reader = csv.reader(f)
            rows = list(reader)

        total = len(rows)
        seen_keys = set()
        dup_count = 0
        short_jd = 0
        valid = 0

        for row in rows:
            record = clean_row(row, category)
            if record is None:
                short_jd += 1
                continue

            # 去重：同一公司同一岗位名只保留一条
            dedup_key = (record["job_title"], record["company"])
            if dedup_key in seen_keys:
                dup_count += 1
                continue
            seen_keys.add(dedup_key)

            all_records.append(record)
            valid += 1

        stats[category] = {
            "原始行数": total,
            "JD过短或为空": short_jd,
            "重复去除": dup_count,
            "有效记录": valid,
        }
        print(f"[{category}] 原始 {total} → 去除短JD {short_jd} → 去重 {dup_count} → 有效 {valid}")

    # 输出目录
    os.makedirs("data", exist_ok=True)
    output_path = os.path.join("data", "cleaned_jobs.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_records, f, ensure_ascii=False, indent=2)

    print(f"\n输出文件: {output_path}")
    print(f"总记录数: {len(all_records)}")
    print(f"\n统计明细:")
    for cat, s in stats.items():
        print(f"  {cat}: {s}")


if __name__ == "__main__":
    main()
