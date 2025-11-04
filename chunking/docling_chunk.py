from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker

class DoclingChunk:
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.chunker = HybridChunker()
        self.converter = DocumentConverter()
        
    def chunk_document(self):
        doc = self.converter.convert(source=self.file_path).document
        chunks = self.chunker.chunk(dl_doc=doc,overlap=20, fix_size=100)
        return chunks
