import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 注意：文件名已改为 pdf_parse.py
from src.parsers.pdf_parser import PDFParser


def test_pdf_parser():
    parser = PDFParser()
    
    # 确保文件路径存在
    pdf_path = "./data/WBGAR25_Chinese.pdf"
    if not os.path.exists(pdf_path):
        print(f"错误: 文件不存在: {pdf_path}")
        print("请确保文件路径正确")
        return
    
    print(f"正在解析: {pdf_path}")
    result = parser.parse(pdf_path)
    
    print(f"\n解析结果:")
    print(f"  文件名: {result.filename}")
    print(f"  总页数: {result.total_pages}")
    print(f"  总块数: {result.total_chunks}")
    print(f"  表格数: {result.table_count}")
    print(f"  原始文本长度: {len(result.raw_text)}")
    
    # 保存结果
    output_path = 'data/test_pdf.md'
    os.makedirs('./test', exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(result.raw_text)
    
    print(f"\n文本已保存到: {output_path}")
    
    # 如果有表格，打印第一个表格
    if result.tables:
        print(f"\n第一个表格预览:")
        print(result.tables[0].get('markdown', '')[:200] + "...")
    
    assert result


if __name__ == "__main__":
    test_pdf_parser()