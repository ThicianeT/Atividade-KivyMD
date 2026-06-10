import os
os.environ['KIVY_GL_BACKEND'] = 'angle_sdl2'
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kivymd
from kivymd.app import MDApp
from kivy.clock import Clock
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.config import Config
from cliente_modbus import ClienteModbus



class MyWidget(MDBoxLayout):
    _tipo = 'HR'
    
    def connectar(self):
        txt_ip = self.ids.txt_ip.text.strip()
        txt_porta = self.ids.txt_porta.text.strip()

        self._cliente = ClienteModbus(txt_ip, int(txt_porta))

        if self._cliente.conectar():
            self.ids.lbl_valor.text = 'Conectado'
        else:
            self.ids.lbl_valor.text = 'Falha na conexao'

    def selecionar_tipo(self, tipo):
        self._tipo = tipo
       
        if tipo == 'MB':
            self.ids.txt_escrita.hint_text = 'Ex: 0,1 2,0 (bit,valor bit,valor)'
        elif tipo == 'FLOAT':
            self.ids.txt_escrita.hint_text = 'Ex: 42.5'
        elif tipo == 'COIL':
            self.ids.txt_escrita.hint_text = 'Ex: 1 ou 0 '
        else:
            self.ids.txt_escrita.hint_text = 'Ex: 42'

    def ler(self):

        end_txt = self.ids.txt_reg.text.strip()
        if not end_txt.isdigit():
            self.ids.lbl_valor.text = 'Endereco invalido'
            return
        end = int(end_txt)
        val = None

        if self._tipo == 'HR':
            val = self._cliente.ler_holding_register(end)

        elif self._tipo == 'COIL':
            val = self._cliente.ler_coil(end)

        elif self._tipo == 'FLOAT':
            val = self._cliente.ler_float(end)

        elif self._tipo == 'MB':
            val = self._cliente.ler_bits_register(end)

        self.ids.lbl_valor.text = str(val) if val is not None else 'Falha'

    def leitura_continua(self):
        if not self.ids.chk_recorrente.active:
            return
        self.ler()
        Clock.schedule_once(lambda dt: self.leitura_continua(), 2)
        
    def escrever(self):
        end_txt = self.ids.txt_reg.text.strip()
        val_txt = self.ids.txt_escrita.text.strip()

        if not end_txt.isdigit():
            self.ids.lbl_valor.text = 'Endereco invalido'
            return

        end = int(end_txt)

        ok = False

        try:

            if self._tipo == 'HR':
                ok = self._cliente.escrever_holding_register(end, int(val_txt))

            elif self._tipo == 'COIL':
                ok = self._cliente.escrever_coil(end, int(val_txt))

            elif self._tipo == 'FLOAT':
                ok = self._cliente.escrever_float(end, float(val_txt))

            elif self._tipo == 'MB':
                comandos = val_txt.split()
                for comando in comandos:
                    b, e = comando.split(',')
                    ok = self._cliente.escrever_bit_register(end, int(b), int(e))
                    if not ok:
                        break 
            else:
                self.ids.lbl_valor.text = self._tipo + ' somente leitura'
                return

        except Exception as ex:
            self.ids.lbl_valor.text = 'Erro: ' + str(ex)
            return

        self.ids.lbl_valor.text = 'OK' if ok else 'Falha'

class ModbusApp(MDApp):
    def build(self):
        return MyWidget()

if __name__ == '__main__':
    Config.set('graphics', 'resizable', True)
    ModbusApp().run()
    
