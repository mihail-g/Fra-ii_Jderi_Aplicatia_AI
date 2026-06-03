import os
import threading
import requests
from llama_cpp import Llama

class LocalLLMManager:
    def __init__(self, model_url="https://huggingface.co/TheBloke/TinyLlama-1.1B-Chat-v1.0-GGUF/resolve/main/tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"):
        self.model_url = model_url
        self.model_name = "tinyllama-1.1b-chat-v1.0.Q4_K_M.gguf"
        self.model_dir = os.path.join("assets", "models")
        self.model_path = os.path.join(self.model_dir, self.model_name)
        
        self.llm = None
        self._is_downloading = False
        self._download_progress = 0.0

    def is_model_downloaded(self):
        return os.path.exists(self.model_path)

    def is_downloading(self):
        return self._is_downloading

    def get_download_progress(self):
        return self._download_progress

    def download_model(self, on_progress=None, on_complete=None, on_error=None):
        if self._is_downloading:
            return
            
        def download_task():
            self._is_downloading = True
            self._download_progress = 0.0
            os.makedirs(self.model_dir, exist_ok=True)
            
            try:
                response = requests.get(self.model_url, stream=True)
                response.raise_for_status()
                
                total_size = int(response.headers.get('content-length', 0))
                downloaded_size = 0
                
                with open(self.model_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded_size += len(chunk)
                            if total_size > 0:
                                self._download_progress = downloaded_size / total_size
                            else:
                                self._download_progress = 0.0
                                
                            if on_progress:
                                on_progress(self._download_progress)
                
                self._is_downloading = False
                if on_complete:
                    on_complete()
                    
            except Exception as e:
                self._is_downloading = False
                if os.path.exists(self.model_path):
                    os.remove(self.model_path)
                if on_error:
                    on_error(str(e))

        threading.Thread(target=download_task, daemon=True).start()

    def load_model(self):
        if not self.is_model_downloaded():
            raise FileNotFoundError("Model file not found. Please download it first.")
        if self.llm is None:
            self.llm = Llama(
                model_path=self.model_path,
                n_ctx=2048,
                n_threads=4, # Use CPU optimally
                verbose=False
            )

    def generate_response_stream(self, prompt, system_prompt="You are a helpful AI assistant."):
        if not self.llm:
            self.load_model()
            
        formatted_prompt = f"<|system|>\n{system_prompt}</s>\n<|user|>\n{prompt}</s>\n<|assistant|>\n"
        
        try:
            stream = self.llm(
                prompt=formatted_prompt,
                max_tokens=512,
                stop=["</s>", "<|user|>", "<|system|>", "\nUser:", "\nYou:", "\nMe:", "You:", "Me:"],
                stream=True
            )
            
            for output in stream:
                yield output["choices"][0]["text"]
                
        except Exception as e:
            yield f"\n\n[Error: {str(e)}]"
