import sys

from brands.generic import *
from brands.siglent import *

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
                        elif "-" in option:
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
                print("Usage scopeconv.py [--scope <brand-scope>] -i=<in>.csv -o=<out>.pwl")
                sys.exit(1)

        options = Optioninator()

        options.register_option("--scope", "-s")
        options.register_option("--input", "-i")
        options.register_option("--output", "-o")
        options.register_option("--out-type", "")
        options.register_option("--channels", "-c")

        options.parse_options(sys.argv)
        
        filin = options.get_option("--input")
        filout = options.get_option("--output")
        otype = options.get_option("--out-type")
        channels = options.get_option("--channels")

        if channels != None:
                channels = channels.split(",")

        if otype == None:
                otype = filout.split('.')[-1]
                
        brand_name = options.get_option("--scope").split('-', 1)
        scope_name = brand_name[1]
        brand_name = brand_name[0]

        brand = None

        match brand_name.lower():
                case "siglent":
                        brand = Siglent()
                case _:
                        print(f"Unrecognized brand name {brand_name.lower()}")
                        sys.exit(1)

        scope = brand.instantiate_scope(scope_name, filin, filout)
        
        match otype.lower():
                case "pwl":
                        scope.cv2pwl(channels)
                case _:
                        print(f"Unrecognized output file type ({otype})")
                        sys.exit(1)

