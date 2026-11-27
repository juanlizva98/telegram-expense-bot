import telebot
import csv
import os
from datetime import datetime

# Conexión con Telegram (Pega aquí el token que te entrega @BotFather)
TOKEN = 'TU_TOKEN_AQUI'
bot = telebot.TeleBot(TOKEN)

# Crear el archivo de gastos si no existe
if not os.path.exists('mis_gastos.csv'):
    with open('mis_gastos.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Fecha', 'Monto', 'Categoría', 'Medio de Pago'])

# Funciones para manejar el límite mensual
def leer_limite():
    if os.path.exists('limite.txt'):
        with open('limite.txt', 'r') as f:
            try:
                return int(f.read().strip())
            except ValueError:
                return None
    return None

def guardar_limite(monto):
    with open('limite.txt', 'w') as f:
        f.write(str(monto))

def calcular_total_debito():
    total = 0
    if os.path.exists('mis_gastos.csv'):
        with open('mis_gastos.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader, None)
            for fila in reader:
                if len(fila) >= 4:
                    try:
                        monto = int(fila[1])
                        medio = fila[3].lower().replace('é', 'e').replace('í', 'i')
                        if medio == 'debito':
                            total += monto
                    except ValueError:
                        continue
    return total

@bot.message_handler(commands=['start'])
def send_welcome(message):
    texto = (
        "¡Hola! Listo para registrar tus gastos.\n\n"
        "Para ver todo lo que puedo hacer, escribe /help"
    )
    bot.reply_to(message, texto)

@bot.message_handler(commands=['help'])
def send_help(message):
    texto = (
        "🆘 **Guía de Comandos:**\n\n"
        "📝 **/gasto [monto] [categoría] [debito/credito]**\n"
        "Anota un gasto. Ej: `/gasto 15000 supermercado debito`\n\n"
        "🎯 **/limite [monto]**\n"
        "Define tu presupuesto del mes. Ej: `/limite 150000`\n\n"
        "📊 **/resumen**\n"
        "Suma tus totales y te muestra cuánto has gastado y tu saldo restante.\n\n"
        "📥 **/exportar**\n"
        "Te envía el archivo CSV (Excel) directo a este chat.\n\n"
        "↩️ **/deshacer**\n"
        "Borra el último gasto que anotaste si te equivocaste."
    )
    bot.reply_to(message, texto, parse_mode='Markdown')

@bot.message_handler(commands=['limite'])
def set_limite(message):
    try:
        partes = message.text.split(' ')
        if len(partes) < 2:
            bot.reply_to(message, "❌ Te faltó el monto. Usa: /limite [monto]")
            return
            
        nuevo_limite = int(partes[1])
        guardar_limite(nuevo_limite)
        
        fmt_limite = f"${nuevo_limite:,.0f}".replace(",", ".")
        bot.reply_to(message, f"✅ ¡Perfecto! Tu presupuesto mensual ha sido fijado en **{fmt_limite}**.", parse_mode='Markdown')
    except ValueError:
        bot.reply_to(message, "❌ El monto debe ser solo números (Ej: 150000).")

@bot.message_handler(commands=['gasto'])
def registrar_gasto(message):
    try:
        partes = message.text.split(' ')
        if len(partes) < 4:
            bot.reply_to(message, "❌ Te faltó un dato. Usa: /gasto [monto] [categoría] [debito/credito]")
            return

        monto = int(partes[1])
        categoria = partes[2].capitalize()
        medio_pago = partes[3].lower().replace('é', 'e').replace('í', 'i')

        # Guardar el gasto primero para que la suma total sea correcta
        fecha = datetime.now().strftime('%Y-%m-%d %H:%M')
        with open('mis_gastos.csv', 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([fecha, monto, categoria.lower(), medio_pago])

        # Preparar la respuesta y calcular el saldo
        saldo_info = ""
        advertencia = ""

        if medio_pago == 'credito':
            advertencia = "\n⚠️ **Cuidado:** Usaste crédito. Trata de ajustarte a tu efectivo disponible."
        elif medio_pago == 'debito':
            limite_actual = leer_limite()
            if limite_actual:
                total_gastado = calcular_total_debito()
                restante = limite_actual - total_gastado
                fmt_restante = f"${restante:,.0f}".replace(",", ".")
                
                # Mostrar el saldo actualizado inmediatamente
                saldo_info = f"\n📉 **Saldo restante:** {fmt_restante}"
                
                # Alertas si te pasas o estás cerca del límite
                if restante < 0:
                    advertencia += "\n🛑 **¡ALERTA ROJA!** Has superado tu presupuesto mensual."
                elif total_gastado >= limite_actual * 0.8:
                    advertencia += "\n⚠️ **¡Precaución!** Te estás quedando sin saldo para el mes."

        # Enviar mensaje final
        respuesta = (
            f"✅ **Gasto anotado:**\n"
            f"💰 Monto: ${monto}\n"
            f"🛒 Ítem: {categoria}\n"
            f"💳 Cuenta: {medio_pago.capitalize()}"
            f"{saldo_info}"
            f"{advertencia}"
        )
        bot.reply_to(message, respuesta, parse_mode='Markdown')

    except ValueError:
        bot.reply_to(message, "❌ El monto debe ser solo números, sin puntos (Ej: 15000).")
    except Exception:
        bot.reply_to(message, "❌ Ocurrió un error al guardar el gasto.")

@bot.message_handler(commands=['resumen'])
def resumen_gastos(message):
    try:
        total_debito = calcular_total_debito()
        total_credito = 0
        
        try:
            with open('mis_gastos.csv', 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                next(reader, None)
                for fila in reader:
                    if len(fila) >= 4:
                        try:
                            monto = int(fila[1])
                        except ValueError:
                            continue 
                        medio = fila[3].lower().replace('é', 'e').replace('í', 'i')
                        if medio == 'credito':
                            total_credito += monto
        except FileNotFoundError:
            bot.reply_to(message, "Aún no tienes gastos registrados.")
            return

        fmt_debito = f"${total_debito:,.0f}".replace(",", ".")
        fmt_credito = f"${total_credito:,.0f}".replace(",", ".")
        fmt_total = f"${(total_debito + total_credito):,.0f}".replace(",", ".")

        respuesta = (
            "📊 **Resumen de tus gastos:**\n\n"
            f"💵 **Débito:** {fmt_debito}\n"
            f"💳 **Crédito:** {fmt_credito}\n"
            f"-------------------\n"
            f"💰 **Total Gastado:** {fmt_total}\n"
        )

        limite = leer_limite()
        if limite:
            restante = limite - total_debito
            fmt_limite = f"${limite:,.0f}".replace(",", ".")
            fmt_restante = f"${restante:,.0f}".replace(",", ".")
            
            if restante < 0:
                respuesta += f"\n🛑 **Presupuesto en rojo:** Te pasaste por ${abs(restante):,.0f}".replace(",", ".")
            else:
                respuesta += f"\n🎯 **Presupuesto restante:** {fmt_restante} de {fmt_limite}"
        else:
            respuesta += "\n💡 *Usa /limite [monto] para definir tu presupuesto y ver tu saldo restante.*"

        bot.reply_to(message, respuesta, parse_mode='Markdown')

    except Exception:
        bot.reply_to(message, "❌ Error al calcular el resumen.")

@bot.message_handler(commands=['exportar'])
def exportar_archivo(message):
    try:
        if os.path.exists('mis_gastos.csv'):
            with open('mis_gastos.csv', 'rb') as archivo:
                bot.send_document(message.chat.id, archivo, caption="📊 Aquí tienes tu registro de gastos en formato CSV.")
        else:
            bot.reply_to(message, "📂 Aún no tienes un archivo de gastos creado.")
    except Exception:
        bot.reply_to(message, "❌ Ocurrió un error al intentar enviar el archivo.")

@bot.message_handler(commands=['deshacer'])
def deshacer_ultimo(message):
    try:
        if not os.path.exists('mis_gastos.csv'):
            bot.reply_to(message, "📂 Aún no tienes un archivo de gastos creado.")
            return

        with open('mis_gastos.csv', 'r', encoding='utf-8') as f:
            filas = list(csv.reader(f))

        if len(filas) <= 1:
            bot.reply_to(message, "⚠️ No hay gastos registrados para borrar.")
            return

        ultimo_gasto = filas.pop()

        with open('mis_gastos.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(filas)

        monto = ultimo_gasto[1]
        categoria = ultimo_gasto[2].capitalize()
        medio = ultimo_gasto[3].capitalize()

        bot.reply_to(message, f"🗑️ **Gasto eliminado correctamente:**\nBorraste el registro de ${monto} en {categoria} ({medio}).", parse_mode='Markdown')

    except Exception:
        bot.reply_to(message, "❌ Ocurrió un error al intentar borrar el registro.")

print("El bot está funcionando con cálculo de saldo inmediato en cada gasto...")
bot.polling()