import pdfplumber
from docx import Document
from pathlib import Path


#===============================================
#统一处理表格行、生成标准 Markdown 表格的公共函数
#================================================
def format_table_to_markdown(table_data):
    """
    公共方法：将二维列表形式的表格数据转换成标准 Markdown 表格字符串。
    适用于 PDF 和 Word 提取出的数据。
    """
    if not table_data:
        return ""

    markdown_lines=[]
    for row_idx, row in enumerate(table_data):
        # 统一的清洗逻辑：防 None，去首尾空格，将单元格内的换行符替换为空格
        clean_row = [
            str(cell).replace("\n"," ").strip()
            if cell else ""
            for cell in row
        ]
        # 拼接当前行
        markdown_lines.append("| "+" | ".join(clean_row)+" |")
        # 如果是第一行（表头），自动生成对应列数的分隔线
        if row_idx == 0:
            separator="| "+" | ".join(["---"]* len(clean_row))+" |"
            markdown_lines.append(separator)
    return "\n".join(markdown_lines)

#=======================
#解析PDF文件
#=======================
def parser_pdf(file_path):
    """
    解析PDF文件
    同时提取文本和表格，
    并将表格转为 Markdown 格式混排在文本中。
    """
    text_list=[]
    # 使用 with 语句打开 PDF 文件，确保文件在使用后自动关闭
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
             # 1. 提取文本
            text=page.extract_text() or ""
            text_list.append(text)

            # 2. 提取表格
            tables=page.extract_tables()
            for i,table in enumerate(tables):
                if not table:
                    continue

                # 3. 调用公共函数生成 Markdown 表格
                markdown_str=format_table_to_markdown(table)

                # 4. 给表格“打个标签”，相当于在文本里给大模型划了重点
                text_list.append(f"\n[PDF 表格 {i+1}]：")
                #markdown_table是一个列表，装着表格的每一行,把这些行用换行符连起来
                text_list.append(markdown_str)
                #保证如果后面还有文字，文字不会紧贴着表格的最后一行
                text_list.append("\n")

        #上一页的末尾和下一页的开头断行分开，防止粘连
        return "\n".join(text_list)


#=======================
#解析Word文件
#=======================
def parse_docx(file_path):
    """
    解析 Word (.docx) 文件
    提取其中的纯文本段落和表格内容，并拼接成一个完整的字符串。
    """
    document=Document(file_path)
    text_list=[]

    # 1.读取段落
    for para in document.paragraphs:
        if para.text.strip():
            text_list.append(para.text)

    # 2.读取表格
    for i,table in enumerate(document.tables):
        # 将 Word 表格转换为二维列表
        # (因为公共函数接收的是二维列表，而 Word 的 table.rows 是对象，需要先转一下)
        table_data=[]
        for row in table.rows:
            table_data.append([cell.text for cell in row.cells])

        # 调用公共函数生成 Markdown 表格
        markdown_str = format_table_to_markdown(table_data)

        text_list.append(f"\n[Word 表格 {i+1}]：")
        text_list.append(markdown_str)
        text_list.append("\n")

    return "\n".join(text_list)


#=======================
#解析TXT文件
#=======================
def parse_txt(file_path):
    text_list=[]
    table_data=[]

    with open(file_path, "r", encoding='utf-8') as f:
        for line in f:
            # 假设用制表符 \t 分割
            if '\t' in line:
                row = line.strip().split('\t')
                table_data.append(row)
            else:
                # 普通文本，直接加进去
                text_list.append(line.strip())

    # 把提取到的二维列表丢进公共函数
    if table_data:
        markdown_str = format_table_to_markdown(table_data)
        text_list.append("\n[TXT 表格提取结果]：")
        text_list.append(markdown_str)
        text_list.append("\n")
        
    return "\n".join(text_list)

       
#=======================
#解析Markdown文件
#=======================
def parse_markdown(file_path):
    with open(file_path, "r", encoding='utf-8-sig') as f:
        return f.read()


#=======================
#根据扩展名选择解析方法(suffix：后缀)
#=======================
def parse_file(file_path):

    suffix=Path(file_path).suffix.lower()

    if suffix == ".pdf":
        return parser_pdf(file_path)
    elif suffix == ".docx":
        return parse_docx(file_path)

    elif suffix == ".txt":
        return parse_txt(file_path)

    elif suffix in [".md", ".markdown"]:
        return parse_markdown(file_path)

    else:
        raise ValueError(
            f"不支持的文件格式：{suffix}"
        )
