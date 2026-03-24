import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageDraw, ImageFont
import qrcode
import io

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class QRGeneratorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Generador de QR Personalizado")
        self.geometry("1000x750")
        
        self.ultima_imagen = None
        
        self.crear_interfaz()
    
    def crear_interfaz(self):
        # Título
        titulo = ctk.CTkLabel(
            self, 
            text="Generador de Código QR Personal",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        titulo.pack(pady=20)
        
        # Frame principal con dos columnas
        frame_principal = ctk.CTkFrame(self, fg_color="transparent")
        frame_principal.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Columna izquierda - Formulario
        frame_izquierdo = ctk.CTkFrame(frame_principal)
        frame_izquierdo.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Frame de campos
        frame_campos = ctk.CTkFrame(frame_izquierdo)
        frame_campos.pack(fill="x", padx=15, pady=15)
        
        # Campo Código
        ctk.CTkLabel(frame_campos, text="Código:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=10, pady=8
        )
        self.entrada_cod = ctk.CTkEntry(frame_campos, width=250, height=35)
        self.entrada_cod.grid(row=0, column=1, padx=10, pady=8)
        
        # Campo CI
        ctk.CTkLabel(frame_campos, text="CI:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=1, column=0, sticky="w", padx=10, pady=8
        )
        self.entrada_ci = ctk.CTkEntry(frame_campos, width=250, height=35)
        self.entrada_ci.grid(row=1, column=1, padx=10, pady=8)
        
        # Campo Nombre
        ctk.CTkLabel(frame_campos, text="Nombre:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=2, column=0, sticky="w", padx=10, pady=8
        )
        self.entrada_nombre = ctk.CTkEntry(frame_campos, width=250, height=35)
        self.entrada_nombre.grid(row=2, column=1, padx=10, pady=8)
        
        # Subcampos
        frame_sub = ctk.CTkFrame(frame_campos, fg_color="transparent")
        frame_sub.grid(row=3, column=0, columnspan=2, pady=10, padx=10, sticky="ew")
        
        # TG
        ctk.CTkLabel(frame_sub, text="TG:", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )
        self.entrada_tg = ctk.CTkEntry(frame_sub, width=100, height=32)
        self.entrada_tg.grid(row=0, column=1, padx=5, pady=5)
        
        # DL
        ctk.CTkLabel(frame_sub, text="DL:", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )
        self.entrada_dl = ctk.CTkEntry(frame_sub, width=100, height=32)
        self.entrada_dl.grid(row=0, column=3, padx=5, pady=5)
        
        # OD
        ctk.CTkLabel(frame_sub, text="OD:", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )
        self.entrada_od = ctk.CTkEntry(frame_sub, width=100, height=32)
        self.entrada_od.grid(row=1, column=1, padx=5, pady=5)
        
        # LP
        ctk.CTkLabel(frame_sub, text="LP:", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=2, sticky="w", padx=5, pady=5
        )
        self.entrada_lp = ctk.CTkEntry(frame_sub, width=100, height=32)
        self.entrada_lp.grid(row=1, column=3, padx=5, pady=5)
        
        # Botones
        frame_botones = ctk.CTkFrame(frame_izquierdo, fg_color="transparent")
        frame_botones.pack(pady=15)
        
        ctk.CTkButton(
            frame_botones, text="Generar QR", command=self.generar_qr,
            width=130, height=40, font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#4CAF50", hover_color="#45a049"
        ).grid(row=0, column=0, padx=5, pady=5)
        
        ctk.CTkButton(
            frame_botones, text="Guardar PNG", command=self.guardar_qr,
            width=130, height=40, font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2196F3", hover_color="#1976D2"
        ).grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkButton(
            frame_botones, text="Ejemplo", command=self.cargar_ejemplo,
            width=130, height=40, font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#FF9800", hover_color="#F57C00"
        ).grid(row=1, column=0, padx=5, pady=5)
        
        ctk.CTkButton(
            frame_botones, text="Limpiar", command=self.limpiar_campos,
            width=130, height=40, font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#f44336", hover_color="#d32f2f"
        ).grid(row=1, column=1, padx=5, pady=5)
        
        # Columna derecha - Vista previa
        frame_derecho = ctk.CTkFrame(frame_principal)
        frame_derecho.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        ctk.CTkLabel(
            frame_derecho, text="Vista Previa",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        self.label_qr = ctk.CTkLabel(frame_derecho, text="")
        self.label_qr.pack(pady=20, expand=True)
    
    def generar_qr_con_patrones(self, texto):
        """
        Genera un QR Code estándar con:
        - 3 cuadrados GRANDES en esquinas (patrones de detección de posición)
        - Múltiples cuadrados PEQUEÑOS distribuidos (patrones de alineación)
        La cantidad y posición de los pequeños depende de la versión del QR
        """
        # Crear QR con versión que permita patrones de alineación
        # Version 7 tiene 6 patrones de alineación en posiciones específicas
        qr = qrcode.QRCode(
            version=7,  # Version 7 = 45x45 módulos con 6 patrones de alineación
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=2,
        )
        qr.add_data(texto)
        qr.make(fit=True)
        
        # Crear imagen del QR estándar
        img_qr = qr.make_image(fill_color="black", back_color="white")
        
        # Obtener la matriz para verificar
        matriz = qr.get_matrix()
        
        # La versión 7 tiene patrones de alineación en las coordenadas:
        # (6,22), (6,38), (22,6), (22,22), (22,38), (38,6), (38,22), (38,38)
        # Pero los de las esquinas se superponen con los de detección
        # Posiciones efectivas: (22,22), (6,22), (22,6), (6,38), (22,38), (38,6), (38,22), (38,38)
        
        return img_qr
    
    def generar_qr(self):
        """Genera el código QR personalizado"""
        cod = self.entrada_cod.get()
        ci = self.entrada_ci.get()
        nombre = self.entrada_nombre.get()
        tg = self.entrada_tg.get()
        dl = self.entrada_dl.get()
        od = self.entrada_od.get()
        lp = self.entrada_lp.get()
        
        if not ci or not nombre:
            messagebox.showwarning("Advertencia", "Por favor, ingresa al menos CI y Nombre.")
            return
        
        try:
            # Crear texto para QR
            texto_qr = f"""Cod:{cod}
CI:{ci}
{nombre}
TG:{tg}
DL:{dl}
OD:{od}
LP:{lp}"""
            
            # Generar QR estándar (automáticamente tiene los patrones correctos)
            img_qr = self.generar_qr_con_patrones(texto_qr)
            img_qr = img_qr.resize((220, 220), Image.Resampling.LANCZOS)
            
            # Crear imagen final con diseño
            ancho_total = 580
            alto_total = 340
            img_final = Image.new('RGB', (ancho_total, alto_total), color='#E8DCC8')
            
            # Pegar QR
            img_final.paste(img_qr, (25, 25))
            
            # Dibujar texto
            draw = ImageDraw.Draw(img_final)
            
            try:
                font_bold = ImageFont.truetype("arial.ttf", 14)
                font_normal = ImageFont.truetype("arial.ttf", 12)
                font_small = ImageFont.truetype("arial.ttf", 10)
            except:
                try:
                    font_bold = ImageFont.truetype("Arial.ttf", 14)
                    font_normal = ImageFont.truetype("Arial.ttf", 12)
                    font_small = ImageFont.truetype("Arial.ttf", 10)
                except:
                    font_bold = font_normal = font_small = ImageFont.load_default()
            
            # Datos a la derecha
            x_datos = 270
            y_inicio = 50
            espaciado = 30
            
            datos = [
                f"Cod: {cod}",
                f"CI: {ci}",
                f"TG: {tg}",
                f"DL: {dl}",
                f"OD: {od}",
                f"LP: {lp}"
            ]
            
            for i, dato in enumerate(datos):
                draw.text((x_datos, y_inicio + i * espaciado), dato, fill='black', font=font_bold)
            
            # Nombre debajo del QR
            draw.text((25, 260), nombre, fill='black', font=font_normal)
            
            # Fecha
            draw.text((25, 295), "E - 2025", fill='black', font=font_small)
            
            # Convertir para mostrar
            img_final_display = img_final.resize((500, 300))
            img_tk = ctk.CTkImage(light_image=img_final_display, size=(500, 300))
            
            self.label_qr.configure(image=img_tk, text="")
            self.label_qr.image = img_tk
            
            self.ultima_imagen = img_final
            
            messagebox.showinfo("Éxito", "QR generado correctamente.\n\n" +
                              "Patrones:\n" +
                              "• 3 cuadrados GRANDES en esquinas\n" +
                              "• Múltiples cuadrados PEQUEÑOS (patrones de alineación)\n" +
                              "distribuidos según estándar QR Code")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar QR: {e}")
    
    def guardar_qr(self):
        """Guarda el QR como PNG"""
        if self.ultima_imagen is None:
            messagebox.showwarning("Advertencia", "Primero genera un código QR.")
            return
        
        ci = self.entrada_ci.get()
        archivo = filedialog.asksaveasfilename(
            defaultextension=".png",
            initialfile=f"QR_{ci}.png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        
        if archivo:
            try:
                self.ultima_imagen.save(archivo)
                messagebox.showinfo("Éxito", f"QR guardado en:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar: {e}")
    
    def limpiar_campos(self):
        """Limpia todos los campos"""
        self.entrada_cod.delete(0, 'end')
        self.entrada_ci.delete(0, 'end')
        self.entrada_nombre.delete(0, 'end')
        self.entrada_tg.delete(0, 'end')
        self.entrada_dl.delete(0, 'end')
        self.entrada_od.delete(0, 'end')
        self.entrada_lp.delete(0, 'end')
        self.label_qr.configure(image=None, text="")
        self.ultima_imagen = None
    
    def cargar_ejemplo(self):
        """Carga datos de ejemplo"""
        self.entrada_cod.delete(0, 'end')
        self.entrada_cod.insert(0, "11004013")
        
        self.entrada_ci.delete(0, 'end')
        self.entrada_ci.insert(0, "5484621")
        
        self.entrada_nombre.delete(0, 'end')
        self.entrada_nombre.insert(0, "CORI VALENCIA NESTOR ALFREDO")
        
        self.entrada_tg.delete(0, 'end')
        self.entrada_tg.insert(0, "13933.26")
        
        self.entrada_dl.delete(0, 'end')
        self.entrada_dl.insert(0, "1781.66")
        
        self.entrada_od.delete(0, 'end')
        self.entrada_od.insert(0, "11353.95")
        
        self.entrada_lp.delete(0, 'end')
        self.entrada_lp.insert(0, "797.65")

if __name__ == "__main__":
    app = QRGeneratorApp()
    app.mainloop()