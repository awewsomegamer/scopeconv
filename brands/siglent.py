from brands.generic import *
import csv
import sys

class Siglent(Brand):
    def __init__(self):
        pass

    def instantiate_scope(self, name, filin, filout):
        match name.lower():
            case "sds8xxhd":
                return Siglent_SDS8XXHD(filin, filout)
            case _:
                print("Scope could not be automatically determined or invalid scope specified")
                sys.exit(1)

class Siglent_SDS8XXHD(Oscilloscope):
    def __get_csv_info__(self):
        with open(self.filin, "r", newline='') as f:
            reader = csv.reader(f, delimiter=',')
            
            for row in reader:
                if str(row[0]) == "Second" and str(row[1]) == "Value":
                    break
                
                self.info[str(row[0])] = str(row[1])

    def __get_bin_info__(self):
        with open(self.filin, "rb") as f:
            pass
            
    def __init__(self, filin, filout):
        self.filin = filin
        self.itype = self.filin.split('.')[-1]
        self.filout = filout
        self.info = {}
        
        print("+ Initializing parser for oscilloscope: Siglent SDS8XX HD")

        try:
            match self.itype.lower():
                case "csv":
                    self.__get_csv_info__()
                case _:
                    print(f"| Unable to get information, unrecognized input type {itype.lower()}")
                    sys.exit(1)
        except Exception as e:
            print(f"| Failed to initialize parser, {str(e)}")
            sys.exit(1)
                
        print(f"| Siglent {self.info['Model']} (SN: {self.info['Serial Number']}, SW: {self.info['Software Version']})")
        print("+-------------------")
        
        print(f"+ {self.info['Source']} ({self.info['Record Length'].split(':')[0]})")
        print(f"| {self.info['Record Length'].split(':')[1]} points, {self.info['Sample Interval']} s sample interval")
        print(f"| {self.info['Vertical Scale']} {self.info['Vertical Units']} / div, {self.info['Horizontal Scale']} {self.info['Horizontal Units']} / div")
        print("+-------------------")
        
    def __get_csv_data__(self):
        converted = []

        try:
            with open(self.filin, "r", newline='') as f:
                reader = csv.reader(f, delimiter=',')
	        
                is_data = False
                data_count = 0
                t0 = 0
                
                for row in reader:
                    if str(row[0]) == "Second" and str(row[1]) == "Value":
                        is_data = True
                        continue
                    if is_data and data_count == 0:
                        t0 = float(row[0])
                        print(f"| t0 = {t0}")
                    if is_data:
                        tn = float(row[0])
                        v = float(row[1])
                        tm = tn - t0                              
                        converted.append([tm,v])
                        data_count += 1
            print(f"| Successfully read in CSV data from {self.filin}")
        except Exception as e:
            print(f"| Failed to read in CSV data ({str(e)}")
            sys.exit(1)
            
        return converted

    def __get_bin_data__():
        converted = []
        
        return converted
        
    def cv2pwl(self):
        print("+ cv2pwl")
        
        converted = None
        
        match self.itype.lower():
            case "csv":
                converted = self.__get_csv_data__()
            case "bin":
                converted = self.__get_csv_data__()
                
        try:
            with open(self.filout, "w") as f:
                writer = csv.writer(f, delimiter=' ')
	        
                for row in converted:
                    writer.writerow(row)

            print(f"| Successfully wrote PWL data to {self.filout}")
        except Exception as e:
            print(f"| Failed to write PWL data ({str(e)})")
            sys.exit(1)
            
        print("+-------------------")
