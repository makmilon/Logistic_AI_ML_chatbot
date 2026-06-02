import os
import time
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import ingest_faq
import ingest_pdf
import ingest_tickets

# Configure logging
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S')

class DataHandler(FileSystemEventHandler):
    """Handles file system events for the data directory."""
    
    def __init__(self):
        self.last_run = {}
        self.debounce_seconds = 2 # Prevent multiple triggers for the same change

    def on_modified(self, event):
        if event.is_directory:
            return
        
        filename = os.path.basename(event.src_path)
        current_time = time.time()
        
        # Debounce logic
        if filename in self.last_run and (current_time - self.last_run[filename]) < self.debounce_seconds:
            return
            
        self.last_run[filename] = current_time

        if filename == "faq.csv":
            logging.info("Detected change in faq.csv. Re-ingesting...")
            try:
                ingest_faq.main()
                logging.info("FAQ ingestion complete.")
            except Exception as e:
                logging.error(f"Error during FAQ ingestion: {e}")
                
        elif filename == "logistics_supply_chain_guide.pdf":
            logging.info("Detected change in logistics_supply_chain_guide.pdf. Re-ingesting...")
            try:
                ingest_pdf.main()
                logging.info("PDF ingestion complete.")
            except Exception as e:
                logging.error(f"Error during PDF ingestion: {e}")
                
        elif filename == "tickets.db":
            logging.info("Detected change in tickets.db. Re-ingesting...")
            try:
                ingest_tickets.main()
                logging.info("Tickets ingestion complete.")
            except Exception as e:
                logging.error(f"Error during tickets ingestion: {e}")

def start_watcher():
    path = "data"
    if not os.path.exists(path):
        os.makedirs(path)
        
    event_handler = DataHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=False)
    
    logging.info(f"Starting auto-ingestion watcher on '{path}' folder...")
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    start_watcher()
