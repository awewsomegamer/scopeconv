import struct
import pprint

class Oscilloscope():
    def cv2pwl(self):
        pass
    
class Brand():    
    def instantiate_scope(self, name, filin, filout):
        pass

class DataDecoder():
    def __init__(self, filin):
        pass

    def get_fields(self):
        return self.fields

class CStructInator():
    def __parse_a_thing_or_two__(self, form, data, offset):
        ret = {}
                    
        for k,v in form.items():
            if type(v) == dict:
                (value, offset) = self.__parse_a_thing_or_two__(v, data, offset)
                ret[k] = value
                continue

            # Assumes little endian
            sz = struct.calcsize(f"<{v}")
            tup = struct.unpack(f"<{v}", data[offset:offset + sz])
            if len(tup) == 0:
                # print("Could not parse")
                pass
            elif len(tup) == 1:
                ret[k] = tup[0]
            else:
                print("Programmer error")
                
            offset += sz

        return (ret, offset)
    
    def __init__(self, form, data, offset):
        (self.ds, offset) = self.__parse_a_thing_or_two__(form, data, offset)

    def get(self):
        return self.ds
