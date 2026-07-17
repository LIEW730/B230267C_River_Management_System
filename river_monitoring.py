from datetime import datetime
import os
#Set for initial data only
river_stations = {
    'Sungai Klang KL': {'state': 'Selangor', 'wqi': 68.3, 'status': '','classes':''},
    'Sungai Muar': {'state': 'Johor', 'wqi': 54.1, 'status': '','classes':''},
    'Sungai Perak': {'state': 'Perak', 'wqi': 85.7, 'status': '','classes':''},
    'Sungai Melaka': {'state': 'Melaka', 'wqi': 42.5, 'status': '','classes':''},
}

reading_log = []
# defined the status
def statusClassification(wqi):
    classes=""
    if wqi <= 31.0:
        return "Class V"
    elif wqi<=51.9:
        return "Class IV"
    elif wqi<=76.5:
        return "Class III"
    elif wqi<=92.7:
        return "Class II"
    else:
        return "Class I"
def class_status(classes):
    if classes == "Class V":
        return "heavily polluted"
    elif classes == "Class IV":
        return "polluted"
    elif classes == "Class III":
        return "moderately polluted"
    elif classes == "Class II":
        return "slightly polluted"
    elif classes == "Class I":
        return "clean"
    return "unknown"

#set the status for each river
def classifyAllStation():
    for station in river_stations.values():
        station['classes'] = statusClassification(station["wqi"])
        station['status'] = class_status(statusClassification(station["wqi"]))
    
#show the river monitoring
def displayStation():
    print("\n========== River Monitoring Stations ==========")
    print(f"{'Station Name':<25} {'State':<12} {'WQI':<8} {'Status'}")
    print("-" * 70)
    for name, data in river_stations.items():
        print(f"{name:<25} {data['state']:<12} {data['wqi']:<8.1f} {data['status']}")
        
    show_alerts_and_history()

#Update the data
def updateStation():
    name = input("Please enter the station name: ")
    state = input("Please enter the state: ")

    while True:
        try:
            wqi = float(input("Enter the WQI value: "))
            if 0<wqi<100:
                break
            else:
                print("Please enter a valid number")
        except ValueError:
            print("Please enter a valid Value")
    if name in river_stations:
            river_stations[name]['wqi'] = wqi
            river_stations[name]['state'] = state
            print(f"Station '{name}' updated with new WQI: {wqi}")
    else:
        river_stations[name] = {'state': state, 'wqi': wqi, 'status': ''}
        print(f"New station '{name}' added.")        
    classifyAllStation()

# real time log the current river reading
def log_monitoring_reading():
    name = input("Enter station name: ").strip()

    if name not in river_stations:
        print(f"Error: Station '{name}' not found.")
        return
    
    while True:
        try:
            wqi = float(input("Enter WQI reading: "))
            if 0 <= wqi <= 100:
                break
            else:
                print("Error: WQI value must be between 0 and 100.")
        except ValueError:
            print("Error: Please enter a valid number.")

    timestamp = datetime.now()
    reading_log.append((timestamp, name, wqi))
    river_stations[name]['wqi'] = wqi
    classifyAllStation()
    
    print(f"Reading logged successfully for {name} at {timestamp.strftime('%Y-%m-%d %H:%M:%S')}")

# Show the alert and history of the river status
def show_alerts_and_history():
    print("\n=== Pollution Alerts ===")
    polluted = False
    for name, data in river_stations.items():
        if data['wqi'] < 51.9:
            print(f"[!] ALERT: {name} in {data['state']} is {data['status']} (WQI: {data['wqi']:.1f})")
            polluted = True
    if not polluted:
        print("All monitored rivers are within acceptable quality levels.")

    print("\n=== Reading History ===")
    if not reading_log:
        print("No readings have been logged yet.")
    else:
        for ts, station, wqi in reading_log:
            print(f"{ts.strftime('%Y-%m-%d %H:%M:%S')} | {station} | WQI: {wqi}")

class RiverStation:
    def __init__(self, name, state, wqi):
        self.name = name
        self.state = state
        self.wqi = wqi
    
    def get_class(self):
        return statusClassification(self.wqi)
    
    def display(self):
        print(f"{self.name} | {self.state} | WQI: {self.wqi:.1f} | {self.get_class()}")

def state_average_analysis():
    from collections import defaultdict
    state_data = defaultdict(list)
    
    for name, data in river_stations.items():
        state_data[data['state']].append(data['wqi'])
    
    averages = {state: sum(wqis)/len(wqis) for state, wqis in state_data.items()}
    
    print("\n=== State-wise Average WQI (Cleanest First) ===")
    for state, avg in sorted(averages.items(), key=lambda x: x[1], reverse=True):
        print(f"{state}: {avg:.2f}")

def trend_analysis():
    if len(reading_log) < 2:
        print("\nInsufficient data for trend analysis. Please log more readings.")
        return
    
    from collections import defaultdict
    station_readings = defaultdict(list)
    
    for _, station, wqi in reading_log:
        station_readings[station].append(wqi)
    
    improvements = {}
    for station, readings in station_readings.items():
        if len(readings) >= 2:
            improvements[station] = max(readings) - min(readings)
    
    if not improvements:
        print("\nInsufficient data for trend analysis.")
        return
    
    best = max(improvements, key=improvements.get)
    worst = min(improvements, key=improvements.get)
    
    print(f"\nGreatest Improvement : {best} (+{improvements[best]:.1f})")
    print(f"\nGreatest Decline/Least Improvement : {worst} ({improvements[worst]:.1f})")

def class_distribution():
    counts = {"Class I":0, "Class II":0, "Class III":0, "Class IV":0, "Class V":0}
    for data in river_stations.values():
        counts[data['classes']] += 1
    
    print("\n=== Class Distribution ===")
    for cls, count in counts.items():
        print(f"{cls}: {count} station(s)")


def export_report():
    try:
        with open("river_data.txt", "w") as f:
            for name, data in river_stations.items():
                f.write(f"{name}, {data['state']}, {data['wqi']}, {data['status']}, {data['classes']}\n")
        print("Report exported successfully to 'river_data.txt'")
    except PermissionError:
        print("Error: Permission denied. Cannot write file.")
    except Exception as e:
        print(f"Error exporting report: {e}")

def load_report():
    try:
        with open("river_data.txt", "r") as f:
            river_stations.clear()
            for line in f:
                parts = [x.strip() for x in line.strip().split(",")]
                if len(parts) == 5:
                    name, state, wqi_str, status, classes = parts
                    river_stations[name] = {
                        'state': state,
                        'wqi': float(wqi_str),
                        'status': status,
                        'classes': classes
                    }
        classifyAllStation()
        print("Data loaded successfully from file.")
    except FileNotFoundError:
        print("Error: File 'river_data.txt' not found.")
    except ValueError:
        print("Error: Invalid WQI value in file.")
    except Exception as e:
        print(f"Error loading file: {e}")

def main_menu():
    classifyAllStation()

    while True:
        print("========== Main Menu ==========")
        print("1. Classify All Stations")
        print("2. Add/Update Station")
        print("3. Log Monitoring Reading")    
        print("4. Trend Analysis")
        print("5. Export Report")
        print("6. Load Report")
        print("0. Exit")
        while True:
            try:
                select = int(input("Select the number: "))
                if select>=0 & select<=6:
                    break
                else:
                    print("Invalid Number")
            except ValueError:
                print("Invalid value")

        match select:
            case 1:
                classifyAllStation()
                displayStation()
            case 2:
                updateStation()
                displayStation()
            case 3:
                log_monitoring_reading()
            case 4:
                state_average_analysis()
                trend_analysis()
                class_distribution()
                
            case 5:
                export_report()
            case 6:
                load_report()
            case 0:
                print("River Management System exit. Thank you")
                break

main_menu()
