import matplotlib.pyplot as plt
import matplotlib.patches as patches

fig, ax = plt.subplots(figsize=(10, 8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis('off')

# Estilos de colores
color_fact = '#1f4e8c'  # Azul oscuro
color_dim = '#2ecc71'   # Verde
text_color = 'white'

# 1. Tabla de Hechos (Centro)
rect_fact = patches.Rectangle((3.5, 3.5), 3, 1, linewidth=2, edgecolor='black', facecolor=color_fact)
ax.add_patch(rect_fact)
ax.text(5, 4.2, 'FACT_VENTAS', color=text_color, fontsize=14, fontweight='bold', ha='center')
ax.text(5, 3.8, 'Cantidad, Importe\nCosto, Margen', color=text_color, fontsize=10, ha='center')

# 2. Dimensiones (Alrededor)
# Dim Fecha (Arriba)
rect_fecha = patches.Rectangle((3.5, 6), 3, 1, linewidth=2, edgecolor='black', facecolor=color_dim)
ax.add_patch(rect_fecha)
ax.text(5, 6.5, 'dim_fecha', color='black', fontsize=12, fontweight='bold', ha='center')
ax.text(5, 6.2, 'Año, Mes, Día', color='black', fontsize=10, ha='center')
ax.annotate('', xy=(5, 4.5), xytext=(5, 6), arrowprops=dict(arrowstyle='->', lw=2))

# Dim Platillo (Izquierda)
rect_platillo = patches.Rectangle((0.5, 3.5), 2.5, 1, linewidth=2, edgecolor='black', facecolor=color_dim)
ax.add_patch(rect_platillo)
ax.text(1.75, 4.2, 'dim_platillo', color='black', fontsize=12, fontweight='bold', ha='center')
ax.text(1.75, 3.8, 'Nombre, Categoría', color='black', fontsize=10, ha='center')
ax.annotate('', xy=(3.5, 4), xytext=(3, 4), arrowprops=dict(arrowstyle='->', lw=2))

# Dim Mesero (Derecha)
rect_mesero = patches.Rectangle((7, 3.5), 2.5, 1, linewidth=2, edgecolor='black', facecolor=color_dim)
ax.add_patch(rect_mesero)
ax.text(8.25, 4.2, 'dim_mesero', color='black', fontsize=12, fontweight='bold', ha='center')
ax.text(8.25, 3.8, 'Nombre, Turno', color='black', fontsize=10, ha='center')
ax.annotate('', xy=(7, 4), xytext=(6.5, 4), arrowprops=dict(arrowstyle='->', lw=2))

# Dim Sucursal (Abajo)
rect_sucursal = patches.Rectangle((3.5, 1), 3, 1, linewidth=2, edgecolor='black', facecolor=color_dim)
ax.add_patch(rect_sucursal)
ax.text(5, 1.5, 'dim_sucursal', color='black', fontsize=12, fontweight='bold', ha='center')
ax.text(5, 1.2, 'Sucursal, Ciudad', color='black', fontsize=10, ha='center')
ax.annotate('', xy=(5, 3.5), xytext=(5, 2), arrowprops=dict(arrowstyle='->', lw=2))

plt.title('Esquema Estrella - Restaurante El Descanso', fontsize=16, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('esquema_estrella.png', dpi=300)
plt.show()