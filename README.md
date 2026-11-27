# 💸 Telegram Expense Tracker Bot

Bot personal en Python para registrar gastos diarios desde Telegram, controlar un presupuesto mensual con alertas automáticas y exportar el historial en formato CSV compatible con Excel.

## ✨ Características

* **Saldo en tiempo real:** Al registrar un gasto con débito, descuenta el monto y muestra al instante cuánto presupuesto queda disponible.
* **Alertas de presupuesto:** Avisa al alcanzar el **80%** del límite mensual y alerta si se supera el presupuesto o si se usa crédito.
* **Sin base de datos externa:** Guarda los registros localmente en `mis_gastos.csv` y el límite en `limite.txt`.
* **Exportación directa:** Envía el archivo `.csv` directamente al chat de Telegram.

## 🛠️ Comandos

| Comando | Descripción | Ejemplo |
| :--- | :--- | :--- |
| `/start` | Inicia el bot. | `/start` |
| `/help` | Muestra la guía de comandos. | `/help` |
| `/limite [monto]` | Fija el presupuesto mensual para débito. | `/limite 200000` |
| `/gasto [monto] [cat] [medio]` | Registra un gasto (`debito` o `credito`). | `/gasto 15000 supermercado debito` |
| `/resumen` | Muestra el desglose de débito, crédito y saldo restante. | `/resumen` |
| `/exportar` | Envía el archivo `mis_gastos.csv` al chat. | `/exportar` |
| `/deshacer` | Elimina el último gasto registrado. | `/deshacer` |

## 🚀 Cómo usarlo

1. **Descarga o clona el repositorio:**
   ```bash
   git clone [https://github.com/juanlizva98/telegram-expense-bot.git](https://github.com/juanlizva98/telegram-expense-bot.git)
   cd telegram-expense-bot