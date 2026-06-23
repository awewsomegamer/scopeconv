from brands.generic import *
import csv
import sys
import struct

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

class bin4_Unit():
    def __init__(self, unit_type, V, A, S):        
        if unit_type == 0:
            Vh = (V >> 32)
            Vl = (V & 0xFFFFFFFF)
            Ah = (A >> 32)
            Al = (A & 0xFFFFFFFF)
            Sh = (S >> 32)
            Sl = (S & 0xFFFFFFFF)
            
            # print(f"{Vl}/{Vh}, {Al}/{Ah}, {Sl}/{Sh}")
            # The specification states to divide the lower 32-bits of V,A,S by their upper 32-bits.
            # If blindly trusted, this would result in division by zero errors as the upper 32-bits
            # are zeroes sometimes. Instead the lower 32-bits are checked, if it is non-zero that unit
            # is present.
            # TODO: The above is just a work around, what if these fractions are actually used for something?
            
            self.unit = ""
            if Vl > 0:
                self.unit += "V"
            if Al > 0:
                self.unit += "A"            
            if Sl > 0:
                self.unit += "S"
        else:
            unit_lut = ["DBV", "DBA", "DB", "VPP", "VDC", "DBM", "SA", "DT_DIV", "PTS", "NULL_SENSE", "DEGREE", "PERCENT"]
            self.unit = unit_lut[unit_type - 1]
        self.V = V
        self.A = A
        self.S = S
        
    def __repr__(self):
        return self.unit

    def __float__(self):
        return 1.0
    
# Data with Unit    
class bin4_DWU():
    def __init__(self, data: double, magnitude: int, unit: bin4_Unit):
        magnitude_lut = {'y':10**-24, 'z':10**-21, 'a':10**-18, 'f':10**-15, 'p':10**-12, 'n':10**-9, 'u':10**-6, 'm':10**-3, '':1, 'k':10**3, 'M':10**6, 'G':10**9, 'T':10**12, 'P':10**15, 'E':10**18, 'Z':10**21, 'Y':10**24}
        self.data = data
        self.magnitude = list(magnitude_lut.keys())[magnitude]
        self.unit = unit
        self.value = data * magnitude_lut[self.magnitude]
        
    def __repr__(self):
        return f"{self.data} {self.magnitude}{str(self.unit)}"

    def __float__(self):
        return self.value
    
class bin4(DataDecoder):
    def __init__(self, filin):
        self.fields = {}
        self.fields["Channels"] = {}
        
        try:
            with open(filin, "rb") as f:
                data = f.read()
        except Exception as e:
            print(f"bin4 decoder failed on file={filin}, {str(e)}")
            sys.exit(1)


        # TODO: There has to be a better way to do this
        form_unit = {
            "unit_type": "I",
            "V": "Q",
            "A": "Q",
            "S": "Q",
            }
        
        form_dwu = {
            "data": "d",
            "magnitude": "I",
            "unit": form_unit,
            }

        form = {
            "version": "I",
            "data_offset": "I",
            "ch1_on": "i",
            "ch2_on": "i",
            "ch3_on": "i",
            "ch4_on": "i",
            "ch1_volt_div_val": form_dwu,
            "ch2_volt_div_val": form_dwu,
            "ch3_volt_div_val": form_dwu,
            "ch4_volt_div_val": form_dwu,
            "ch1_vert_offset": form_dwu,
            "ch2_vert_offset": form_dwu,
            "ch3_vert_offset": form_dwu,
            "ch4_vert_offset": form_dwu,
            "digital_on": "I",
            "d1_on": "I",
            "d2_on": "I",
            "d3_on": "I",
            "d4_on": "I",
            "d5_on": "I",
            "d6_on": "I",
            "d7_on": "I",
            "d8_on": "I",
            "d9_on": "I",
            "d10_on": "I",
            "d11_on": "I",
            "d12_on": "I",
            "d13_on": "I",
            "d14_on": "I",
            "d15_on": "I",
            "d16_on": "I",
            "time_div": form_dwu,
            "time_delay": form_dwu,
            "wave_length": "I",
            "sample_rate": form_dwu,
            "digital_wave_length": "I", 
            "digital_sample_rate": form_dwu,
            "ch1_probe": "d",
            "ch2_probe": "d",
            "ch3_probe": "d",
            "ch4_probe": "d",
            "data_width": "B",
            "byte_order": "B",
            "resv0": "x" * 6, # Not sure what this is, not noted in the specification
            "hori_div_num": "i",
            "ch1_vert_code_per_div": "i",
            "ch2_vert_code_per_div": "i",
            "ch3_vert_code_per_div": "i",
            "ch4_vert_code_per_div": "i",
            "math1_on": "i", # math1_switch -> math1_on
            "math2_on": "i", # math2_switch -> math2_on
            "math3_on": "i", # math3_switch -> math3_on
            "math4_on": "i", # math4_switch -> math4_on
            "math1_vdiv_val": form_dwu,
            "math2_vdiv_val": form_dwu,
            "math3_vdiv_val": form_dwu,
            "math4_vdiv_val": form_dwu,
            "math1_vpos_val": form_dwu,
            "math2_vpos_val": form_dwu,
            "math3_vpos_val": form_dwu,
            "math4_vpos_val": form_dwu,
            "math1_store_len": "I",
            "math2_store_len": "I",
            "math3_store_len": "I",
            "math4_store_len": "I",
            "math1_f_time": "d",
            "math2_f_time": "d",
            "math3_f_time": "d",
            "math4_f_time": "d",
            "math_vert_code_per_div": "i",
            "resv1": "x" * 384, # Not sure what this is, not noted in the specification
            "ch1_insert": "I",
            "ch2_insert": "I",
            "ch3_insert": "I",
            "ch4_insert": "I",
            "ch5_insert": "I",
            "ch6_insert": "I",
            "ch7_insert": "I",
            "ch8_insert": "I",   
            "math1_insert": "I",
            "math2_insert": "I",
            "math3_insert": "I",
            "math4_insert": "I",
            "d1_insert": "I",
            "d2_insert": "I",
            "d3_insert": "I",
            "d4_insert": "I",
            "d5_insert": "I",
            "d6_insert": "I",
            "d7_insert": "I",
            "d8_insert": "I",
            "d9_insert": "I",
            "d10_insert": "I",
            "d11_insert": "I",
            "d12_insert": "I",
            "d13_insert": "I",
            "d14_insert": "I",
            "d15_insert": "I",
            "d16_insert": "I",
            "ch1_move": "I",
            "ch2_move": "I",
            "ch3_move": "I",
            "ch4_move": "I",
            "ch5_move": "I",
            "ch6_move": "I",
            "ch7_move": "I",
            "ch8_move": "I",
            "math1_move": "I",
            "math2_move": "I",
            "math3_move": "I",
            "math4_move": "I",
            "d1_move": "I",
            "d2_move": "I",
            "d3_move": "I",
            "d4_move": "I",
            "d5_move": "I",
            "d6_move": "I",
            "d7_move": "I",
            "d8_move": "I",
            "d9_move": "I",
            "d10_move": "I",
            "d11_move": "I",
            "d12_move": "I",
            "d13_move": "I",
            "d14_move": "I",
            "d15_move": "I",
            "d16_move": "I",
            "mem_switch0": "i",
            "mem_switch1": "i",
            "mem_switch2": "i",
            "mem_switch3": "i",
            "mem_wave_format0": "H",
            "mem_wave_format1": "H",
            "mem_wave_format2": "H",
            "mem_wave_format3": "H",
            "resv2": "x"*8, # Not sure what this is, not noted in the specification
            "mem_vdiv_val0": form_dwu,
            "mem_vdiv_val1": form_dwu,
            "mem_vdiv_val2": form_dwu,
            "mem_vdiv_val3": form_dwu,
            "mem_vpos_val0": form_dwu,
            "mem_vpos_val1": form_dwu,
            "mem_vpos_val2": form_dwu,
            "mem_vpos_val3": form_dwu,
            "resv3": "x"*320, # Not sure what this is, not noted in the specification
            "mem_hdiv_val0": form_dwu,
            "mem_hdiv_val1": form_dwu,
            "mem_hdiv_val2": form_dwu,
            "mem_hdiv_val3": form_dwu,
            "mem_hpos_val0": form_dwu,
            "mem_hpos_val1": form_dwu,
            "mem_hpos_val2": form_dwu,
            "mem_hpos_val3": form_dwu,
            "resv4": "x"*32, # Not sure what this is, not noted in the specification
            "mem_store_len0": "I",
            "mem_store_len1": "I",
            "mem_store_len2": "I",
            "mem_store_len3": "I",
            "mem_f_time0": "d",
            "mem_f_time1": "d",
            "mem_f_time2": "d",
            "mem_f_time3": "d",
            "mem_vert_code_per_div0": "I",
            "mem_vert_code_per_div1": "I",
            "mem_vert_code_per_div2": "I",
            "mem_vert_code_per_div3": "I",
            "mem_insert0": "I",
            "mem_insert1": "I",
            "mem_insert2": "I",
            "mem_insert3": "I",
            "mem_move0": "I",
            "mem_move1": "I",
            "mem_move2": "I",
            "mem_move3": "I",
            "mem_probe_fval0": "d",
            "mem_probe_fval1": "d",
            "mem_probe_fval2": "d",
            "mem_probe_fval3": "d",
            "resv5": "x"*16, # Not sure what this is, not noted in the specification
            "zoom_switch": "i",
            "zoom_td_val": form_dwu,
            "zoom_trig_delay_val": form_dwu,
            "zoom_vdiv_val0": form_dwu,
            "zoom_vdiv_val1": form_dwu,
            "zoom_vdiv_val2": form_dwu,
            "zoom_vdiv_val3": form_dwu,
            "zoom_vdiv_val4": form_dwu,
            "zoom_vdiv_val5": form_dwu,
            "zoom_vdiv_val6": form_dwu,
            "zoom_vdiv_val7": form_dwu,
            "zoom_vpos_val0": form_dwu,
            "zoom_vpos_val1": form_dwu,
            "zoom_vpos_val2": form_dwu,
            "zoom_vpos_val3": form_dwu,
            "zoom_vpos_val4": form_dwu,
            "zoom_vpos_val5": form_dwu,
            "zoom_vpos_val6": form_dwu,
            "zoom_vpos_val7": form_dwu,
        }

        form_struct = CStructInator(form, data, 0).get()
        
        for k,v in form.items():
            if v == form_dwu:
                strdat = form_struct[k]
                try:
                    unit = bin4_Unit(strdat["unit"]["unit_type"],
                                     strdat["unit"]["V"],
                                     strdat["unit"]["A"],
                                     strdat["unit"]["S"])
                    form_struct[k] = bin4_DWU(strdat["data"], strdat["magnitude"], unit)
                except Exception as e:
                    print(f"Failed to convert {k} to class form, {str(e)}")
                    print(strdat)
            
        self.fields["raw"] = form_struct
        self.fields["wave"] = {}
        
        bytes_per_data = form_struct["data_width"] + 1
        data_width = bytes_per_data * 8
        endianess = '<' if not form_struct["byte_order"] else '>'

        div_count = form_struct["hori_div_num"] # "grid"
        time_div = form_struct["time_div"] # s/div
        
        self.fields["wave"]["analog"] = { "pt_count": form_struct["wave_length"],
                                          "sample_rate": form_struct["sample_rate"],
                                          "data_width": data_width, }
        self.fields["wave"]["digital"] = { "pt_count": form_struct["digital_wave_length"],
                                           "sample_rate": form_struct["digital_sample_rate"],
                                           "data_width": data_width }

        pprint.pprint(self.fields["raw"])
        
        offset = form_struct["data_offset"]
        def get_data(prefix, count, offset):
            center_code = 2**(data_width - 1)
            
            for i in range(1, count + 1):
                name = f"{prefix}{i}"
                
                enabled_key = f"{name}_on"
                if not enabled_key in form_struct or not form_struct[enabled_key]:
                    continue
                
                print(f"| Channel {prefix}{i} enabled")

                cdict = {}

                cdict["info"] = {}
                cdict["info"]["insert"] = form_struct[f"{name}_insert"]
                cdict["info"]["move"] = form_struct[f"{name}_move"]
                cdict["info"]["probe"] = form_struct[f"{name}_probe"]

                vertical_code = form_struct[f"{name}_vert_code_per_div"]
                vertical_offset = form_struct[f"{name}_vert_offset"]
                volts_per_div = form_struct[f"{name}_volt_div_val"]
                probe_atten = form_struct[f"{name}_probe"]
                
                cdict["info"]["vertical_code"] = vertical_code
                cdict["info"]["vertical_offset"] = vertical_offset
                cdict["info"]["volts_per_div"] = volts_per_div
                cdict["info"]["probe_attenuation"] = probe_atten
                
                # TODO: Abstract wave length
                length = form_struct["wave_length"]
                
                raw_data_length = length * data_width
                raw_data_start = offset + raw_data_length * (i - 1)
                raw_data = data[raw_data_start : raw_data_start + raw_data_length]
                offset += raw_data_length

                cdict["data"] = {}
                
                for i in range(length):
                    char = 'H' if data_width == 16 else 'B'
                    pt = struct.unpack(f"{endianess}{char}", raw_data[i * bytes_per_data : i * bytes_per_data + bytes_per_data])[0]

                    v = (float(pt - center_code) * (float(volts_per_div) * float(probe_atten))) / float(vertical_code) + float(vertical_offset)

                    # TODO: For some reason voltage values are 10x below what they should be. volts_per_div seems to be the main cause
                    #       as when the scope is on 0.2 (200 mV) per div, the parsed value reads 0.02 V instead. This is the __repr__
                    #       output of the DWU class, so there shouldn't be any multiplication silliness, just the raw data + unit's name
                    #       in which case either I am parsing it wrong or the scope is writing it down incorrectly
                    # NOTE: I don't think the documentation notes that you have to multiply by probe_attenuation, but it makes the numbers work out
                    time_delay = form_struct["time_delay"]
                    sample_rate = self.fields["wave"]["analog"]["sample_rate"]
                    t = -(float(time_div) * float(div_count) / 2) - float(time_delay) + i * (1 / float(sample_rate))
                    cdict["data"][t] = v

                self.fields["Channels"][f"{prefix}{i}".upper()] = cdict

        # Is this how the blocks are ordered?
        get_data("ch", 4, offset)
        get_data("math", 4, offset)
        if "digital_on" in form_struct and form_struct["digital_on"]:
            get_data("d", 16, offset)

        pprint.pprint(self.fields)
        
                    
class csv4(DataDecoder):
    def __init__(self, filin):
        self.fields = {}
        self.fields["Channels"] = {}
        
        try:
            with open(filin, "r", newline='') as f:
                reader = csv.reader(f, delimiter=',')

                source = ""
            
                for row in reader:
                    try:
                        a = float(row[0])
                        b = float(row[1])
                        self.fields["Channels"][source]["data"][a] = b
                    except Exception as e:
                        if row[0] == "Source":
                            source = row[1]
                            self.fields["Channels"][source] = {}
                            self.fields["Channels"][source]["data"] = {}
                        elif row[0] != "Second":
                            self.fields[row[0]] = row[1]
                            
        except Exception as e:
            print(f"csv4 decoder failed on file={filin}, {str(e)}")
            sys.exit(1)

        print(f"| Siglent {self.fields['Model']} (SN: {self.fields['Serial Number']}, SW: {self.fields['Software Version']})")
        print(f"+-------------------")

        print(f"+ {list(self.fields['Channels'].keys())[0]}")
        print(f"| {self.fields['Record Length'].split(':')[1]} points, {self.fields['Sample Interval']} s sample interval")
        print(f"| {self.fields['Vertical Scale']} {self.fields['Vertical Units']} / div, {self.fields['Horizontal Scale']} {self.fields['Horizontal Units']} / div")
        print(f"+-------------------")
        
        
class Siglent_SDS8XXHD(Oscilloscope):
    def __init__(self, filin, filout):
        self.filin = filin
        self.itype = self.filin.split('.')[-1]
        self.filout = filout
        self.info = {}

        print("+ Initializing parser for oscilloscope: Siglent SDS8XX HD")
        try:
            match self.itype.lower():
                case "csv":
                    self.decoder = csv4(filin)
                case "bin":
                    self.decoder = bin4(filin)
                case _:
                    print(f"| Unable to get information, unrecognized input type {itype.lower()}")
                    sys.exit(1)
        except Exception as e:
            print(f"| Failed to initialize parser, {str(e)}")
            sys.exit(1)

    def cv2pwl(self, channels):
        print(f"+ cv2pwl({channels})")

        if channels == None:
            channels = list(self.decoder.get_fields()["Channels"].keys())
            print(f"| No channels specified, converting all available channels ({channels})")
        
        for channel in channels:
            try:
                data = self.decoder.get_fields()["Channels"][channel]["data"]
            except Exception as e:
                print(f"| Failed to get data for channel {channel}")
                continue

            converted = []

            t0 = None
            for k,v in data.items():
                if t0 == None:
                    t0 = k

                converted.append([k - t0, v])

            try:
                with open(f"{self.filout}-{channel}", "w") as f:
                    writer = csv.writer(f, delimiter=' ')
	        
                    for row in converted:
                        writer.writerow(row)

                    print(f"| Successfully wrote PWL data to {self.filout}-{channel}")
            except Exception as e:
                print(f"| Failed to write PWL data ({str(e)}-{channel})")
                
        print("+-------------------")
