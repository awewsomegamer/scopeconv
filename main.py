import csv
import sys

class Oscilloscope():
        def cv2pwl():
                pass

class Siglent_SDS8XXHD(Oscilloscope):
        def __init__(self, filin, filout):
                self.filin = filin
                self.filout = filout
                self.info = {}
                
                print("+ Initializing parser for oscilloscope: Siglent SDS8XX HD")

                with open(self.filin, newline='') as f:
                        reader = csv.reader(f, delimiter=',')

                        for row in reader:
                                self.info[str(row[0])] = str(row[1])

                                if str(row[0]) == "Second" and str(row[1]) == "Value":
                                        break

                print(f"| Siglent {self.info['Model']} (SN: {self.info['Serial Number']}, SW: {self.info['Software Version']})")
                print("+-------------------")
                
                print(f"+ {self.info['Source']} ({self.info['Record Length'].split(':')[0]})")
                print(f"| {self.info['Record Length'].split(':')[1]} points, {self.info['Sample Interval']} s sample interval")
                print(f"| {self.info['Vertical Scale']} {self.info['Vertical Units']} / div, {self.info['Horizontal Scale']} {self.info['Horizontal Units']} / div")
                print("--------------------")
                
        def cv2pwl(self):
                converted = []

                with open(self.filin, newline='') as f:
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
                                if is_data:
                                        tn = float(row[0])
                                        v = float(row[1])
                                        tm = tn - t0                              
                                        converted.append([tm,v])
                                        data_count += 1
                                
                with open(self.filout, "w") as f:
                        writer = csv.writer(f, delimiter=' ')
	                
                        for row in converted:
                                writer.writerow(row)

class Optioninator():
        def __init__(self):
                self.options = {}
                self.option_values = {}
                
                pass

        def register_option(self, option, char_opt):
                if option in self.options and self.options[option] != char_opt:
                        print(f"Programmer Error: attempting to register option {option} with a different character association ({self.options[option]} != {char_opt})")
                        sys.exit(1)
                
                self.options[option] = char_opt
                
                pass

        def parse_options(self, argv):
                keys = list(self.options.keys())
                values = list(self.options.values())
                
                for i in range(len(argv)):
                        option = argv[i]
                        value = ""
                        
                        if "=" in option:
                                option = option.split('=')
                                value = option[1]
                                option = option[0]
                        else:
                                value = argv[i + 1]
                                
                        if option in values:
                                option = keys[values.index(option)]
                                        
                        if option in keys:
                                self.option_values[option] = value
                                
        
        def get_option(self, option):
                try:
                        return self.option_values[option]
                except Exception as e:
                        return None
        
                        
if __name__ == "__main__":
        if (len(sys.argv) < 3):
                print("Usage scopeconv.py [--scope <scope>] -i=<in>.csv -o=<out>.pwl")
                sys.exit(1)

        options = Optioninator()

        options.register_option("--scope", "-s")
        options.register_option("--input", "-i")
        options.register_option("--output", "-o")
        options.register_option("--out-type", "")

        options.parse_options(sys.argv)
        
        filin = options.get_option("--input")
        filout = options.get_option("--output")
        otype = options.get_option("--out-type")

        if otype == None:
                otype = filout.split('.')[-1]

        match options.get_option("--scope").lower():
                case "siglent_sds8xxhd":
                        scope = Siglent_SDS8XXHD(filin, filout)
                case _:
                        print("Scope could not be automatically determined or invalid scope specified")
                        sys.exit(1)
                        
        match otype.lower():
                case "pwl":
                        scope.cv2pwl()
                case _:
                        print(f"Unrecognized output file type ({otype})")
                        sys.exit(1)

