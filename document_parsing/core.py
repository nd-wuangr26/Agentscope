import os
from pathlib import Path
from docling.document_converter import DocumentConverter
import os
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import (
    PdfPipelineOptions,
    PictureDescriptionApiOptions
)
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc.document import ImageRefMode
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()


class DocumentParser:
    def __init__(self, file_path: str):
        self.file_path = file_path

    # Neu trong tai lieu khong co hinh anh thi chi can dung ham parse binh thuong
    def parse(self):
        source = Path(self.file_path)
        doc = DocumentConverter.convert(source).document
        return doc.export_to_markdown()
    
    # Neu trong tai lieu co hinh anh thi can dung ham parse voi annotation de mo ta hinh anh
    def convert_with_image_annotation(self):
        # Thay đổi API key cho Together AI hoặc provider khác
        api_key = os.getenv("TOGETHER_API_KEY")  # hoặc API_KEY tương ứng
        model = "google/gemma-3n-E4B-it"
        
        # Cấu hình cho Llama Vision model
        picture_desc_api_option = PictureDescriptionApiOptions(
            # URL cho Together AI (hoặc provider khác hỗ trợ Llama)
            url="https://api.together.xyz/v1/chat/completions",
            prompt="Describe this image in sentences in a single paragraph",
            params=dict(
                model=model,
                max_tokens=512,  # Giới hạn tokens cho response
                temperature=0.1,  # Giảm temperature để có response ổn định hơn
                ),
            headers={
                "Authorization": "Bearer " + api_key,
                "Content-Type": "application/json",
            },
            timeout=120,  # Tăng timeout vì Llama model có thể chậm hơn
        )

        pipeline_options = PdfPipelineOptions(
            do_picture_description=True,
            picture_description_options=picture_desc_api_option,
            enable_remote_services=True,
            generate_picture_images=True,
            images_scale=2,
        )

        converter = DocumentConverter(
            format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)}
        )
        
        conv_res = converter.convert(source=self.file_path)
        return conv_res
    
    def export_function_md_with_image_ref(conv_res, output_path:str, replace_blank:str="_"):
        output_dir = Path(output_path)
        output_dir.mkdir(parents=True, exist_ok=True)
        doc_filename = conv_res.input.file.stem.replace(" ", replace_blank)

        # Save markdown with externally referenced pictures
        md_filename = output_dir / f"{doc_filename}.md"
        conv_res.document.save_as_markdown(md_filename, image_mode=ImageRefMode.REFERENCED, include_annotations=True)
        
if __name__ == "__main__":
    # Example usage
    file_path = "/home/quang/My_Project/Agentscope/document/2502.13595v3.pdf"  # Thay đổi đường dẫn tới tài liệu của bạn
    output_path = "output"  # Thay đổi đường dẫn tới thư mục xuất markdown

    parser = DocumentParser(file_path)
    
    # Nếu tài liệu không có hình ảnh
    # markdown_content = parser.parse()
    # print(markdown_content)

    # Nếu tài liệu có hình ảnh và cần mô tả hình ảnh
    conv_res = parser.convert_with_image_annotation()
    DocumentParser.export_function_md_with_image_ref(conv_res, output_path)
    print(f"Markdown with image annotations saved to {output_path}")