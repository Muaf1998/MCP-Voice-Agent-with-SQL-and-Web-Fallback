import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QTextEdit, QVBoxLayout, QWidget
from PyQt5.QtCore import QThread, pyqtSignal, Qt

# Import agent dependencies
from tools.transcription import transcribe_audio
from main import agent_executor


class AgentWorker(QThread):
    """
    Background thread to run the Whisper transcription and LangChain agent
    so the PyQt GUI doesn't freeze while thinking.
    """
    update_chat_signal = pyqtSignal(str)
    finished_signal = pyqtSignal()

    def run(self):
        try:
            self.update_chat_signal.emit(
                "\\n[Listening...] (Speak for 5 seconds)")
            transcript = transcribe_audio(duration=5)

            if not transcript:
                self.update_chat_signal.emit(
                    "\\n❌  Could not hear anything clearly. Try again.")
            else:
                self.update_chat_signal.emit(f"\\n🗣️  You: {transcript}")
                self.update_chat_signal.emit("[Thinking...]")

                response = agent_executor.invoke({"input": transcript})
                answer = response.get("output", "Error getting response.")

                self.update_chat_signal.emit(f"\\n🤖  Agent: {answer}")

        except Exception as e:
            self.update_chat_signal.emit(f"\\n❌  Error: {str(e)}")

        finally:
            self.finished_signal.emit()


class VoiceAgentApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MCP Voice Agent")
        self.setGeometry(100, 100, 500, 600)

        # Main layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Chat History Text Area
        self.chat_history = QTextEdit()
        self.chat_history.setReadOnly(True)
        self.chat_history.setStyleSheet(
            "font-size: 14pt; padding: 10px; border-radius: 5px;")
        self.chat_history.append("🎙️ Welcome to the MCP Voice Agent!")
        self.chat_history.append("Click 'Push to Talk' and ask a question.\\n")
        layout.addWidget(self.chat_history)

        # Push to Talk Button
        self.record_btn = QPushButton("Push to Talk")
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                font-size: 16pt; 
                font-weight: bold; 
                padding: 15px; 
                border-radius: 8px;
            }
            QPushButton:disabled {
                background-color: #9E9E9E;
            }
        """)
        self.record_btn.clicked.connect(self.start_recording)
        layout.addWidget(self.record_btn)

        self.worker = None

    def start_recording(self):
        # Disable button while recording/thinking
        self.record_btn.setEnabled(False)
        self.record_btn.setText("Listening...")
        self.record_btn.setStyleSheet(
            "background-color: #f44336; color: white; font-size: 16pt; font-weight: bold; padding: 15px; border-radius: 8px;")

        # Start background agent worker
        self.worker = AgentWorker()
        self.worker.update_chat_signal.connect(self.update_chat)
        self.worker.finished_signal.connect(self.recording_finished)
        self.worker.start()

    def update_chat(self, text):
        self.chat_history.append(text)
        # Scroll to bottom
        scrollbar = self.chat_history.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def recording_finished(self):
        # Re-enable button
        self.record_btn.setEnabled(True)
        self.record_btn.setText("Push to Talk")
        self.record_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                font-size: 16pt; 
                font-weight: bold; 
                padding: 15px; 
                border-radius: 8px;
            }
            QPushButton:disabled {
                background-color: #9E9E9E;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = VoiceAgentApp()
    window.show()
    sys.exit(app.exec_())
