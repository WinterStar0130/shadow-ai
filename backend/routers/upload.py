import io
import re
import zipfile
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .. import crud
from ..database import get_db
from ..schemas import UploadResponse
from ..routers.auth import get_current_user, security

router = APIRouter(prefix='/api', tags=['upload'])

# .docx / .dotx 等 Office Open XML 格式的 MIME 类型
DOCX_MIME_TYPES = {
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.template',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document.macroenabled.12',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.template.macroenabled.12',
    'application/msword',
}


def _extract_docx_text(file_bytes: bytes) -> str:
    """从 .docx / .dotx ZIP 包中提取纯文本。"""
    try:
        zf = zipfile.ZipFile(io.BytesIO(file_bytes))
        # 主文档在 word/document.xml
        xml_content = zf.read('word/document.xml').decode('utf-8')
        # 去除 XML 标签
        text = re.sub(r'<[^>]+>', '', xml_content)
        # 清理多余空白
        text = re.sub(r'[ \t]+', '', text)
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()
    except Exception:
        return ''


@router.post('/upload', response_model=UploadResponse)
async def upload_file(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    file: UploadFile | None = File(None),
    paper: str | None = Form(None),
    report: str | None = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    content = ''
    filename = '文本输入'
    file_type = 'text'

    if file:
        raw_bytes = await file.read()
        filename = file.filename or '上传文件'
        mime = file.content_type or 'application/octet-stream'

        if mime in DOCX_MIME_TYPES or filename.endswith(('.docx', '.dotx', '.doc')):
            content = _extract_docx_text(raw_bytes)
            file_type = 'docx'
            if not content:
                raise HTTPException(status_code=400, detail='无法从 Word 文件中提取文本，请确认文件格式正确。')
        else:
            # 纯文本文件直接解码
            content = raw_bytes.decode('utf-8', errors='ignore')
            file_type = 'text'
            if not content.strip():
                raise HTTPException(status_code=400, detail='上传文件内容为空。')
    elif paper:
        content = paper
        filename = '论文正文'
        file_type = 'paper'
    elif report:
        content = report
        filename = '检测报告'
        file_type = 'report'
    else:
        raise HTTPException(status_code=400, detail='未提供上传内容。')

    upload_record = crud.save_upload(db, current_user, filename, file_type, content)
    crud.save_usage(db, current_user, 'upload', f'{file_type} 上传: {filename}')

    return {'message': '上传成功', 'id': upload_record.id}
