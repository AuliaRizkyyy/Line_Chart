import pandas as pd
import re
from bokeh.plotting import figure, show, output_file
from bokeh.models import ColumnDataSource, HoverTool, DatetimeTickFormatter

file_path = 'soal_chart_bokeh.txt'

with open(file_path, 'r') as f:
    text = f.read()

# Pisahkan per sesi berdasarkan kata 'Timestamp:'
sessions = text.split('Timestamp: ')
data = []

for session in sessions[1:]: # Lewati bagian kosong di awal
    lines = session.strip().split('\n')
    ts_str = lines[0].strip() # Ambil baris pertama sebagai waktu

    # Cari baris ringkasan 'sender' untuk mendapatkan Bitrate total
    for line in lines:
        if 'sender' in line:
            # Cari angka dan satuan (misal: 90.6 Mbits/sec atau 774 Kbits/sec)
            match = re.search(r'([\d.]+)\s+([MK]bits/sec|bits/sec)', line)
            if match:
                val = float(match.group(1))
                unit = match.group(2)

                # Konversi semua ke satuan Mbps (Mega bits per second)
                if 'Kbits' in unit:
                    bitrate = val / 1000
                elif 'Mbits' in unit:
                    bitrate = val
                else: # bits/sec
                    bitrate = val / 1000000

                data.append({'waktu': ts_str, 'bitrate': bitrate})
            break

# Buat DataFrame dan urutkan berdasarkan waktu
df = pd.DataFrame(data)
df['waktu'] = pd.to_datetime(df['waktu'])
df = df.sort_values('waktu')

source = ColumnDataSource(df)

# Buat kanvas grafik
p = figure(
    title="Analisis Bitrate Jaringan (iperf Logs)",
    x_axis_type='datetime',
    x_axis_label='Waktu (Tanggal & Jam)',
    y_axis_label='Bitrate (Mbps)',
    height=500, width=1000,
    tools="pan,wheel_zoom,box_zoom,reset,save"
)

p.xaxis.formatter = DatetimeTickFormatter(
    seconds="%Y-%m-%d %H:%M",
    minsec="%Y-%m-%d %H:%M",
    minutes="%Y-%m-%d %H:%M",
    hourmin="%Y-%m-%d %H:%M",
    hours="%Y-%m-%d %H:%M",
    days="%Y-%m-%d %H:%M",
    months="%Y-%m-%d %H:%M",
    years="%Y-%m-%d %H:%M"
)

# Memiringkan label sumbu X agar tidak saling menabrak (45 derajat)
p.xaxis.major_label_orientation = 0.785

# Menambahkan garis dan titik data
p.line(x='waktu', y='bitrate', source=source, line_width=2, color="#2c3e50", legend_label="Bitrate")
p.circle(x='waktu', y='bitrate', source=source, size=6, color="#e74c3c", fill_alpha=0.7)

# 4. TOOLTIP (Muncul saat kursor diarahkan ke titik)
hover = HoverTool(tooltips=[
    ("Waktu", "@waktu{%Y-%m-%d %H:%M:%S}"),
    ("Bitrate", "@bitrate Mbps")
], formatters={'@waktu': 'datetime'})
p.add_tools(hover)

show(p)