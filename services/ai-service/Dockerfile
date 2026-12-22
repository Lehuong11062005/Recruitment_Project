FROM python:3.11-slim

# Tạo user non-root UID 1000 theo yêu cầu của Hugging Face Spaces
RUN useradd -m -u 1000 user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    HF_HOME=/home/user/.cache/huggingface \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Cài PyTorch bản CPU-only trước để giảm kích thước image (~600MB thay vì >3GB)
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu "torch>=2.2.0"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy mã nguồn và cấp quyền cho user 1000
COPY --chown=user:user app ./app

RUN mkdir -p /home/user/.cache/huggingface && chown -R user:user /home/user /app
USER user

# Tải sẵn mô hình Sentence-BERT vào image để khởi động nhanh, không bị timeout
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')"

EXPOSE 7860

CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
