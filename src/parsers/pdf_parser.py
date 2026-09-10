'''
Docling 在初始化时尝试从 Hugging Face 下载模型，但网络连接有问题（SSL 错误）。
这在中国的网络环境下很常见。

使用 Docling 并且遇到了网络问题。
使用 pdfplumber 替代 Docling，这样就不需要下载任何模型了。
'''
# 老师写的代码路径
# D:\学习\AI Agent\07【企业级项目】企业级RAG问答系统\1企业级RAG问答系统\代码\rag_project\src\parsers\pdf_parse.py
import io
from pathlib import Path
from typing import Optional, List, Dict

import pdfplumber

from src.parsers.base import BaseParser, ParseResult
from src.parsers.chunker import TextChunker
from src.parsers.cleaner import TextCleaner
from src.parsers.table_parser import TableProcessor


class PDFParser(BaseParser):
    def __init__(self,
                 chunker: Optional[TextChunker] = None,
                 cleaner: Optional[TextCleaner] = None,
                 table_processor: Optional[TableProcessor] = None
                 ):
        """
        初始化 PDF 解析器
        Args:
            chunker: 文本分块器
            cleaner: 文本清洗器
            table_processor: 表格处理器
        """
        self.chunker = chunker if chunker else TextChunker()
        self.cleaner = cleaner if cleaner else TextCleaner()
        self.table_processor = table_processor if table_processor else TableProcessor()

    def parse(self, file_path: str) -> ParseResult:
        """
        解析 PDF 文件
        Args:
            file_path: PDF 文件路径
            
        Returns:
            ParseResult: 解析结果
        """
        text_content = []
        tables = []
        total_pages = 0
        
        try:
            with pdfplumber.open(file_path) as pdf:
                total_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    # 提取文本
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
                    
                    # 提取表格
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table_data in page_tables:
                            if table_data and len(table_data) > 1:
                                md_table = self._table_to_markdown(table_data)
                                tables.append({
                                    'table_number': len(tables) + 1,
                                    'page': page_num,
                                    'markdown': md_table,
                                    'rows': len(table_data) - 1,  # 减去表头行
                                    'cols': len(table_data[0]) if table_data else 0
                                })
        except Exception as e:
            print(f"解析 PDF 时出错: {e}")
            return ParseResult(
                filename=Path(file_path).name,
                total_pages=0,
                total_chunks=0,
                table_count=0,
                chunks=[],
                raw_text="",
                tables=[],
                metadata={'parser': 'pdfplumber', 'file_path': file_path, 'error': str(e)}
            )

        raw_text = '\n\n'.join(text_content)
        
        # 清洗文本
        cleaned_text = self.cleaner.clean(raw_text)
        
        # 合并表格
        merged_tables = self.table_processor.merge_tables(tables)
        
        # 分块
        chunks = self.chunker.split(cleaned_text, merged_tables)

        return ParseResult(
            filename=Path(file_path).name,
            total_pages=total_pages,
            total_chunks=len(chunks),
            table_count=len(merged_tables),
            chunks=chunks,
            raw_text=raw_text,
            tables=merged_tables,
            metadata={
                'parser': 'pdfplumber',
                'file_path': file_path,
                'total_pages': total_pages
            }
        )

    def parse_from_bytes(self, file_bytes: bytes, filename: str) -> ParseResult:
        """
        从字节流解析 PDF
        
        Args:
            file_bytes: PDF 文件的字节流
            filename: 文件名
            
        Returns:
            ParseResult: 解析结果
        """
        text_content = []
        tables = []
        total_pages = 0
        
        try:
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                total_pages = len(pdf.pages)
                
                for page_num, page in enumerate(pdf.pages, 1):
                    # 提取文本
                    text = page.extract_text()
                    if text:
                        text_content.append(text)
                    
                    # 提取表格
                    page_tables = page.extract_tables()
                    if page_tables:
                        for table_data in page_tables:
                            if table_data and len(table_data) > 1:
                                md_table = self._table_to_markdown(table_data)
                                tables.append({
                                    'table_number': len(tables) + 1,
                                    'page': page_num,
                                    'markdown': md_table,
                                    'rows': len(table_data) - 1,
                                    'cols': len(table_data[0]) if table_data else 0
                                })
        except Exception as e:
            print(f"解析 PDF 字节流时出错: {e}")
            return ParseResult(
                filename=filename,
                total_pages=0,
                total_chunks=0,
                table_count=0,
                chunks=[],
                raw_text="",
                tables=[],
                metadata={'parser': 'pdfplumber', 'file_path': filename, 'error': str(e)}
            )

        raw_text = '\n\n'.join(text_content)
        
        # 清洗文本
        cleaned_text = self.cleaner.clean(raw_text)
        
        # 合并表格
        merged_tables = self.table_processor.merge_tables(tables)
        
        # 分块
        chunks = self.chunker.split(cleaned_text, merged_tables)

        return ParseResult(
            filename=filename,
            total_pages=total_pages,
            total_chunks=len(chunks),
            table_count=len(merged_tables),
            chunks=chunks,
            raw_text=raw_text,
            tables=merged_tables,
            metadata={
                'parser': 'pdfplumber',
                'file_path': filename,
                'total_pages': total_pages
            }
        )

    def _table_to_markdown(self, table_data: List[List]) -> str:
        """
        将表格数据转换为 Markdown 格式
        
        Args:
            table_data: 表格数据，第一行为表头
            
        Returns:
            str: Markdown 格式的表格
        """
        if not table_data or len(table_data) < 2:
            return ""
        
        # 获取表头（第一行）
        headers = [str(cell).strip() if cell else "" for cell in table_data[0]]
        
        # 获取数据行
        rows = table_data[1:]
        
        # 构建 Markdown 表格
        md_lines = []
        
        # 表头行
        md_lines.append('|' + '|'.join(headers) + '|')
        
        # 分隔线
        md_lines.append('|' + '|'.join(['---'] * len(headers)) + '|')
        
        # 数据行
        for row in rows:
            # 确保每行列数一致
            cells = [str(cell).strip() if cell else "" for cell in row]
            # 补齐或截断
            if len(cells) < len(headers):
                cells.extend([''] * (len(headers) - len(cells)))
            elif len(cells) > len(headers):
                cells = cells[:len(headers)]
            md_lines.append('|' + '|'.join(cells) + '|')
        
        return '\n'.join(md_lines)

    def supported_extensions(self) -> List[str]:
        """
        返回支持的文件扩展名
        
        Returns:
            List[str]: 支持的文件扩展名列表
        """
        return [".pdf", ".PDF"]