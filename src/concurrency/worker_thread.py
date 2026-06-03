import threading
import time

class AlgorithmWorker(threading.Thread):
    def __init__(self, target, on_progress=None, on_complete=None, get_delay=None):
        super().__init__()
        self.target = target
        self.on_progress = on_progress
        self.on_complete = on_complete
        self.get_delay = get_delay
        self.is_running = True
        self.daemon = True

    def run(self):
        try:
            # Wrap the algorithm's run method to handle progress callbacks
            results = self.target(callback=self._handle_progress)
            if self.on_complete:
                self.on_complete(results)
        except Exception as e:
            print(f"Error in worker thread: {e}")
            if self.on_complete:
                self.on_complete(None)

    def _handle_progress(self, *args):
        if not self.is_running:
            raise InterruptedError("Worker stopped by user")
        
        if self.get_delay:
            time.sleep(self.get_delay())
            
        if self.on_progress:
            self.on_progress(*args)

    def stop(self):
        self.is_running = False
