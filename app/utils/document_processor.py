"""
文档处理工具：文本提取和分块
"""
import os
from typing import List, Tuple
from pathlib import Path
import PyPDF2
from docx import Document as DocxDocument
from app.core.config import settings
from app.core.logging import log


class DocumentProcessor:
    """文档处理器"""
    
    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """从 PDF 提取文本"""
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            log.error(f"PDF 文本提取失败: {e}")
            raise
    
    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """从 DOCX 提取文本"""
        try:
            doc = DocxDocument(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except Exception as e:
            log.error(f"DOCX 文本提取失败: {e}")
            raise
    
    @staticmethod
    def extract_text_from_txt(file_path: str) -> str:
        """从 TXT 提取文本"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            log.error(f"TXT 文本提取失败: {e}")
            raise
    
    @classmethod
    def extract_text(cls, file_path: str, file_type: str) -> str:
        """
        根据文件类型提取文本
        
        Args:
            file_path: 文件路径
            file_type: 文件类型
            
        Returns:
            提取的文本
        """
        if file_type == "pdf":
            return cls.extract_text_from_pdf(file_path)
        elif file_type == "docx":
            return cls.extract_text_from_docx(file_path)
        elif file_type == "txt":
            return cls.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"不支持的文件类型: {file_type}")
    
    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = None,
        chunk_overlap: int = None
    ) -> List[str]:
        """
        将文本分块
        
        Args:
            text: 输入文本
            chunk_size: 块大小
            chunk_overlap: 块重叠大小
            
        Returns:
            文本块列表
        """
        if chunk_size is None:
            chunk_size = settings.CHUNK_SIZE
        if chunk_overlap is None:
            chunk_overlap = settings.CHUNK_OVERLAP
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            
            # 尝试在句子边界处分割
            if end < text_length:
                last_period = chunk.rfind('。')
                last_newline = chunk.rfind('\n')
                last_break = max(last_period, last_newline)
                
                if last_break > chunk_size * 0.5:  # 至少保留一半内容
                    end = start + last_break + 1
                    chunk = text[start:end]
            
            if chunk.strip():
                chunks.append(chunk.strip())
            
            start = end - chunk_overlap
        
        return chunks
    
    @classmethod
    def process_document(cls, file_path: str, file_type: str) -> Tuple[str, List[str]]:
        """
        完整处理文档：提取文本并分块
        
        Args:
            file_path: 文件路径
            file_type: 文件类型
            
        Returns:
            (完整文本, 文本块列表)
        """
        try:
            # 提取文本
            full_text = cls.extract_text(file_path, file_type)
            
            # 分块
            chunks = cls.chunk_text(full_text)
            
            log.info(f"文档处理完成: {len(chunks)} 个文本块")
            
            return full_text, chunks
        
        except Exception as e:
            log.error(f"文档处理失败: {e}")
            raise

