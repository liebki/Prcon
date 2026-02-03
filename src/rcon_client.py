import socket
import time

from util.minecraft_colors import minecraft_to_ansi, color_text
from util.ui_utils import clear_console, choose_from_list, show_pre_app_screen
from util.config_manager import load_config, save_config, load_selected_model, save_selected_model
from util.keyring_manager import load_api_key, get_api_key_status, save_api_key
from util.openrouter_api import fetch_free_models, send_llm_request
from util.rcon_protocol import create_packet, parse_response

class RconClient:
    """Simple RCON client for Minecraft servers."""
    
    def __init__(self, host, port, password):
        """Initialize RCON client with server details."""
        self.host = host
        self.port = port
        self.password = password
        self.socket: socket.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.request_id = 0
        self.llm_api_key = load_api_key()
        self.llm_model = load_selected_model()
        self.model_cache = []
    
    def connect(self):
        """Connect to RCON server and authenticate."""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((self.host, self.port))

        self._send_command(3, self.password)
        response_data = self.socket.recv(1024)

        if len(response_data) < 4:
            raise Exception("Authentication failed")
        print("Connected to RCON server")
    
    def disconnect(self):
        """Close connection to RCON server."""
        if self.socket:
            self.socket.close()
            print("Disconnected from RCON server")
    
    def _send_command(self, command_type, command_str):
        """Send a command to the server."""
        self.request_id += 1
        packet = create_packet(self.request_id, command_type, command_str)

        self.socket.sendall(packet)
        time.sleep(0.1)
    
    def execute(self, command):
        """Execute a command and return response."""
        self._send_command(2, command)
        response_data = self.socket.recv(4096)
        return parse_response(response_data)
    
    def show_llm_notice(self):
        """Show LLM usage notice."""
        print(color_text("LLM features", "96"))
        print("Use /apikey <key> to set the key and save it")
        print("The key expires after 30 days and must be entered again")
        print("Use /models to pick a free model")
        print("Use /setmodel <model> to set it manually")
        print("Use /ask <query> for a normal reply")
        print("Use /cmd <query> for a suggested command")
        print("Use /exc DANGER <query> to run a suggested command")
        print()

    def show_welcome(self):
        """Show welcome screen with status."""
        status, days = get_api_key_status()
        print(color_text("Minecraft RCON Client", "92"))
        if status == "valid":
            print(f"Api key status: valid, {days} days left")
        elif status == "expired":
            print("Api key status: expired")
        else:
            print("Api key status: missing")
        if self.llm_model:
            print(f"Selected model: {self.llm_model}")
        else:
            print("Selected model: none")
        print()
        self.show_llm_notice()

    def ensure_llm_ready(self):
        """Check for api key and model."""
        if not self.llm_api_key:
            print("No api key set")
            print("Use /apikey <key>")
            return False
        
        if not self.llm_model:
            print("No model selected")
            print("Use /models and /setmodel <model>")
            return False
        return True

    def handle_llm_commands(self, command):
        """Handle LLM commands and return True if handled."""
        if command.startswith("/apikey "):
            key = command.split(" ", 1)[1].strip()
            if not key:
                print("Missing api key")
                return True
            
            if save_api_key(key):
                self.llm_api_key = key
                print("Api key saved")
            else:
                print("Api key not saved")
            return True

        if command == "/models":
            try:
                models = fetch_free_models()
                self.model_cache = models
                if not models:
                    print("No models found")
                    return True
                
                selected = choose_from_list(models, "Select a model")
                if not selected:
                    print("No model selected")
                    return True
                
                self.llm_model = selected
                save_selected_model(selected)
                print(f"Model set to {selected}")

            except Exception as e:
                print(f"Model fetch error: {e}")
            return True

        if command.startswith("/setmodel "):
            model_input = command.split(" ", 1)[1].strip()
            if not model_input:
                print("Missing model")
                return True
            
            if model_input.isdigit() and self.model_cache:
                index = int(model_input)
                if index < 1 or index > len(self.model_cache):
                    print("Model index out of range")
                    return True
                
                model = self.model_cache[index - 1]
            else:
                model = model_input
            self.llm_model = model
            save_selected_model(model)
            print(f"Model set to {model}")
            return True

        if command.startswith("/ask "):
            query = command.split(" ", 1)[1].strip()
            if not query:
                print("Missing query")
                return True
            if not self.ensure_llm_ready():
                return True
            try:
                response = send_llm_request(self.llm_api_key, self.llm_model, query)
                print(response if response else "No response")
            except Exception as e:
                print(f"LLM error: {e}")
            return True

        if command.startswith("/cmd "):
            query = command.split(" ", 1)[1].strip()
            if not query:
                print("Missing query")
                return True
            if not self.ensure_llm_ready():
                return True
            prompt = "You are a Minecraft server command generator. Convert user requests into valid Minecraft commands. Know: /plugins or /pl lists plugins. /list shows players. /weather controls weather. /time manages time. /gamemode sets mode. /say broadcasts. /give adds items. /kill removes entities. Return ONLY the command. No markdown, no quotes, no explanation. Just the command."
            try:
                response = send_llm_request(self.llm_api_key, self.llm_model, query, prompt)
                if response:
                    print("Suggested command")
                    print(response)
                else:
                    print("No response")
            except Exception as e:
                print(f"LLM error: {e}")
            return True

        if command.startswith("/exc "):
            parts = command.split(" ", 2)
            if len(parts) < 3 or parts[1] != "DANGER":
                print("Usage: /exc DANGER <query>")
                return True
            query = parts[2].strip()
            if not query:
                print("Missing query")
                return True
            if not self.ensure_llm_ready():
                return True
            prompt = "You are a Minecraft server command generator. Convert user requests into valid Minecraft commands. Know: /plugins or /pl lists plugins. /list shows players. /weather controls weather. /time manages time. /gamemode sets mode. /say broadcasts. /give adds items. /kill removes entities. Return ONLY the command. No markdown, no quotes, no explanation. Just the command."
            try:
                response = send_llm_request(self.llm_api_key, self.llm_model, query, prompt)
                if not response:
                    print("No response")
                    return True
                
                command_text = response.strip()
                if not command_text.startswith("/"):
                    command_text = "/" + command_text

                print("Command to execute")
                print(command_text)

                print("Executing")
                result = self.execute(command_text)

                if result:
                    print(minecraft_to_ansi(result))
                else:
                    print("No response")
            except Exception as e:
                print(f"LLM error: {e}")
            return True

        return False
    
    def handle_command(self, command):
        """Process command, execute custom or send to server."""
        if command == "/clear":
            clear_console()
            self.show_welcome()
            return
        
        if command.startswith("/apikey") or command.startswith("/models") or command.startswith("/setmodel") or command.startswith("/ask") or command.startswith("/cmd") or command.startswith("/exc"):
            if self.handle_llm_commands(command):
                return
        else:
            if not command.startswith("/"):
                command = "/" + command
                
            response = self.execute(command)
            if response:
                colored_response = minecraft_to_ansi(response)
                print(colored_response)
            else:
                print("No response")
    
    def interactive_mode(self):
        """Run interactive command loop."""
        print(color_text("Connected to Minecraft RCON", "92"))
        print("Type quit to exit")
        print("Type /exit to close the app gracefully")
        print("Type /clear to clear and show help")
        print()
        
        while True:
            try:
                command = input("> ").strip()
                
                if not command:
                    continue
                
                if command.lower() == "quit" or command.lower() == "/exit":
                    print("Goodbye!")
                    break
                
                self.handle_command(command)
                
            except KeyboardInterrupt:
                print()
                break
            except Exception as e:
                print(f"Error: {e}")


def main():
    """Main entry point."""
    show_pre_app_screen()
    temp_client = RconClient("", 0, "")

    clear_console()
    temp_client.show_welcome()
    
    host = input("Server host (default: localhost): ").strip() or "localhost"
    port_str = input("Server port (default: 25575): ").strip() or "25575"
    password = input("RCON password: ").strip()
    
    try:
        port = int(port_str)
    except ValueError:
        print("Invalid port number")
        return
    
    client = RconClient(host, port, password)
    
    try:
        client.connect()
        client.show_welcome()
        client.interactive_mode()
    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
