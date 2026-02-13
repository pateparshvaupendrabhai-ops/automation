"""
Simple log viewer utility
View your webhook and trade logs easily
"""
import os
from datetime import datetime

def view_logs(log_file='logs/webhook.log', lines=50):
    """View last N lines of a log file"""
    if not os.path.exists(log_file):
        print(f"❌ Log file not found: {log_file}")
        return
    
    print(f"\n{'='*80}")
    print(f"📋 Viewing: {log_file}")
    print(f"📅 Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*80}\n")
    
    with open(log_file, 'r', encoding='utf-8') as f:
        all_lines = f.readlines()
        last_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
        
        for line in last_lines:
            print(line.rstrip())
    
    print(f"\n{'='*80}")
    print(f"📊 Total lines in file: {len(all_lines)}")
    print(f"{'='*80}\n")


def menu():
    """Interactive menu to view different logs"""
    while True:
        print("\n" + "="*60)
        print("📊 LOG VIEWER")
        print("="*60)
        print("1. View webhook alerts (last 50 lines)")
        print("2. View webhook details (last 50 lines)")
        print("3. View trade logs (last 50 lines)")
        print("4. View all webhook alerts")
        print("5. View all webhook details")
        print("6. View all trade logs")
        print("7. Exit")
        print("="*60)
        
        choice = input("\nEnter choice (1-7): ").strip()
        
        if choice == '1':
            view_logs('logs/webhook.log', 50)
        elif choice == '2':
            view_logs('logs/webhook_alerts.log', 50)
        elif choice == '3':
            view_logs('logs/trades.log', 50)
        elif choice == '4':
            view_logs('logs/webhook.log', 999999)
        elif choice == '5':
            view_logs('logs/webhook_alerts.log', 999999)
        elif choice == '6':
            view_logs('logs/trades.log', 999999)
        elif choice == '7':
            print("\n👋 Goodbye!\n")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")


if __name__ == '__main__':
    if not os.path.exists('logs'):
        print("\n❌ No logs directory found. Start the webhook server first!\n")
    else:
        menu()
