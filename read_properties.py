from ir_data_dto import IrDataDTO
from led_notice import LedNotice
import configparser
import re

class ReadProperties:
    def __init__(self):
        from main import led_notice
        self.codelist = {}

    def read(self, path):
        config = configparser.RawConfigParser()
        config.read(path)
        for sec in config.sections():
            for key, value in config.items(sec):
                key = re.sub(r'\\20', ' ', key)
                self.codelist[key] = IrDataDTO(sec,value.split(":")[0],value.split(":")[1],value.split(":")[2])
                # print(sec)
                # print(key)
                # print(value)

    def get_codelist(self):
        return self.codelist

