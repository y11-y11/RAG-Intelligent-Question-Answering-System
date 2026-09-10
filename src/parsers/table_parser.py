from typing import List,Dict,Optional

import pandas as pd

class TableProcessor:
    '''
    表格解析器
    '''
    def markdown_to_dataframe(self, table_markdown: str) -> Optional[pd.DataFrame]:
        '''
        将Markdown表格转换为DataFrame
        Args:
            table_markdown: Markdown格式的表格
        Returns:
            pandas DataFrame:转换后的DataFrame
        '''
        if not table_markdown or not table_markdown.strip():
            return None
        
        # 按行分割
        lines = [line.strip() for line in table_markdown.split('\n') if line.strip()]
        
        if len(lines) < 2:  # 至少需要表头和分隔线
            return None
        
        # 解析表头
        header_line = lines[0]
        headers = [cell.strip() for cell in header_line.split('|')[1:-1]]
        
        if not headers:  # 没有有效的表头
            return None
        
        # 跳过分割线（第二行），从第三行开始解析数据
        data = []
        for line in lines[2:]:
            if '|' in line:
                cells = [cell.strip() for cell in line.split('|')[1:-1]]
                # 如果数据行列数与表头一致，或者少于表头（用空值填充）
                if len(cells) == len(headers):
                    data.append(cells)
                elif len(cells) < len(headers):
                    # 补全缺失的列
                    cells.extend([''] * (len(headers) - len(cells)))
                    data.append(cells)
                # 如果数据列多于表头，截断
                elif len(cells) > len(headers):
                    data.append(cells[:len(headers)])
        
        if not data:  # 没有数据行
            return pd.DataFrame(columns=headers)
        
        return pd.DataFrame(data, columns=headers)
        
    def dataframe_to_text(self,df:pd.DataFrame) -> str:
        '''
        将DataFrame转换为Markdown表格
        Args:
            df: DataFrame对象
        Returns:
            str: Markdown表格字符串
        '''
        if df.empty:  # DataFrame为空
            return ''

        # 生成文本数据
        parts = ['表格内容']
        parts.append('|'.join(df.columns))

        for _,row in df.iterrows():        # 遍历每行数据
            parts.append('|'.join(row))     # 拼接每行数据

        return '\n'.join(parts)             # 转成字符串进行返回


    def table_to_text(self, table_markdown:str) -> str:
        '''
        将Markdown表格转换为纯文本
        Args:
            table_markdown: Markdown格式的表格
        Returns:
            str: 纯文本字符串
        '''
        df = self.markdown_to_dataframe(table_markdown)
        if df is None:  # 无法转换
            return ''

        return self.dataframe_to_text(df)

    def merge_tables(self, tables:list[dict]) -> list[dict]:
        '''
        合并跨页的拆分表格
        Args:
            tables: 表格数据,page,cols,Markdown,row
        Returns:
            str: 合并后的Markdown表格字符串
        '''
        if len(tables) <= 1:  # 表格数量小于等于1
            return tables
        merged = [tables[0]] # 拿表格第一个数据    

        for i in range(1,len(tables)):
            current = tables[i]
            last = merged[-1]       # 获取上个表格

            # 判断是否需要合并
            should_merge = (
                current.get('cols') == last.get('cols') and
                current.get('page') == last.get('page') + 1
            )

            if should_merge:
                last['markdown'] += '\n' + current.get('markdown')      # 合并Markdown
                if 'row' in last and 'row' in current:
                    last['row'] += current.get('row')       # 合并行号
            else:
                merged.append(current)

        return merged

    def extract_key_value(self, table_text:str) -> dict[str,str]:
        '''
        从markdown表格中提取键值对
        Args:
            table_markdown: markdown表格字符串
        Returns:
            dict[str,str]: 键值对字典
        '''
        df = self.markdown_to_dataframe(table_text)
        if df is None or len(df.columns)<2: 
            return {}

        result = {}

        for _,row in df.iterrows():
            key = str(row.iloc[0].strip())
            value = str(row.iloc[1].strip())

            if key:
                result[key] = value
        return result