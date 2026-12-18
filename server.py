import os
from datetime import datetime
from zoneinfo import ZoneInfo

from mcp.server.mcpserver import MCPServer

mcp = MCPServer("Alat Saya")


@mcp.tool()
def waktu_sekarang(zona: str = "Asia/Jakarta") -> str:
    """Mengembalikan tanggal dan jam saat ini untuk zona waktu tertentu (contoh: Asia/Jakarta)."""
    try:
        sekarang = datetime.now(ZoneInfo(zona))
    except Exception:
        return f"Zona waktu '{zona}' tidak dikenal. Contoh yang valid: Asia/Jakarta, UTC."
    return sekarang.strftime("%A, %d %B %Y, %H:%M:%S %Z")


@mcp.tool()
def hitung_position_size(
    saldo: float,
    risiko_persen: float,
    entry: float,
    stop_loss: float,
) -> dict:
    """Menghitung ukuran posisi dari manajemen risiko.

    saldo: modal akun (dalam mata uang akun)
    risiko_persen: persen saldo yang siap dirisikokan per trade (contoh: 1)
    entry: harga masuk
    stop_loss: harga stop loss
    """
    if saldo <= 0 or risiko_persen <= 0:
        return {"error": "Saldo dan risiko_persen harus lebih dari 0."}
    jarak = abs(entry - stop_loss)
    if jarak == 0:
        return {"error": "Entry dan stop loss tidak boleh sama."}
    risiko_uang = saldo * risiko_persen / 100
    ukuran = risiko_uang / jarak
    return {
        "risiko_uang": round(risiko_uang, 2),
        "jarak_stop_loss": round(jarak, 5),
        "ukuran_posisi_unit": round(ukuran, 4),
        "nilai_posisi": round(ukuran * entry, 2),
    }


@mcp.tool()
def hitung_risk_reward(entry: float, stop_loss: float, take_profit: float) -> dict:
    """Menghitung rasio risk:reward dari harga entry, stop loss, dan take profit."""
    risiko = abs(entry - stop_loss)
    imbalan = abs(take_profit - entry)
    if risiko == 0:
        return {"error": "Entry dan stop loss tidak boleh sama."}
    return {
        "risiko": round(risiko, 5),
        "imbalan": round(imbalan, 5),
        "rasio_rr": round(imbalan / risiko, 2),
    }


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8000")),
    )
