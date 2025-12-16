import json
from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import patch
from django.db import IntegrityError
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Producto, Cliente, Empresa, Egreso, ProductosEgreso

class VentasCoverageTests(TestCase):
    
    def setUp(self):
        """Configuración inicial para todos los tests"""
        self.client = Client()

        self.user = User.objects.create_superuser(
            username='admin', 
            email='admin@test.com', 
            password='password123'
        )
        self.client.login(username='admin', password='password123')

        self.empresa = Empresa.objects.create(
            nombre="Mi Tiendita",
            domicilio="Calle Falsa 123",
            telefono="123456"
        )

        self.producto = Producto.objects.create(
            codigo="PROD001",
            descripcion="Coca Cola",
            precio=20.50,
            costo=15.00,
            cantidad=100.00
        )

        self.cliente = Cliente.objects.create(
            codigo="CLI001",
            nombre="Juan Perez",
            telefono="55555555"
        )

        self.egreso = Egreso.objects.create(
            fecha_pedido=date.today(),
            cliente=self.cliente,
            total=100.00,
            pagado=100.00,
            comentarios="Venta inicial",
            ticket=True,
            desglosar=True
        )

        ProductosEgreso.objects.create(
            egreso=self.egreso,
            producto=self.producto,
            cantidad=1,
            precio=20.50,
            subtotal=17.67,
            iva=2.83,
            total=20.50
        )

    def test_model_methods(self):
        self.assertEqual(str(self.cliente), "Juan Perez")
        self.assertEqual(str(self.producto), "Coca Cola")
        self.assertEqual(str(self.empresa), "Mi Tiendita")
        self.assertEqual(str(self.egreso), str(self.egreso.id))
        json_prod = self.producto.toJSON()
        self.assertEqual(json_prod['descripcion'], "Coca Cola")

    def test_dashboard_view(self):
        url = reverse('Dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertIn('total_ventas', response.context)
        self.assertIn('data_grafica', response.context)

    def test_ventas_lista_view(self):
        url = reverse('Ventas')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Juan Perez") 

    def test_login_logout(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302) 

    def test_clientes_crud(self):
        response = self.client.get(reverse('Clientes'))
        self.assertEqual(response.status_code, 200)

        url_add = reverse('AddCliente')
        data = {'codigo': 'CLI002', 'nombre': 'Maria', 'telefono': '111'}
        response = self.client.post(url_add, data)
        self.assertEqual(response.status_code, 302) 
        self.assertTrue(Cliente.objects.filter(codigo='CLI002').exists())

        data_force_error = {'codigo': 'CLI_UNIQUE', 'nombre': 'Test Error', 'telefono': '000'}
        with patch('ventas.forms.AddClienteForm.save', side_effect=IntegrityError):
            response = self.client.post(url_add, data_force_error)
            messages = list(response.wsgi_request._messages)
            self.assertTrue(any("YA EXISTE" in str(m) for m in messages))

        url_edit = reverse('EditCliente')
        data_edit = {
            'id_personal_editar': self.cliente.pk,
            'codigo': 'CLI001',
            'nombre': 'Juan Editado',
            'telefono': '999999'
        }
        self.client.post(url_edit, data_edit)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.nombre, "Juan Editado")

        url_delete = reverse('DeleteCliente')
        self.client.post(url_delete, {'id_personal_eliminar': self.cliente.pk})
        self.assertFalse(Cliente.objects.filter(pk=self.cliente.pk).exists())

    def test_productos_crud(self):

        response = self.client.get(reverse('Productos'))
        self.assertEqual(response.status_code, 200)

        url_add = reverse('AddProducto')
        data = {
            'codigo': 'NUEVO', 'descripcion': 'Test Prod', 
            'costo': 10, 'precio': 20, 'cantidad': 50
        }
        self.client.post(url_add, data)
        self.assertTrue(Producto.objects.filter(codigo='NUEVO').exists())

        data_force_error = {
            'codigo': 'NUEVO_UNIQUE', 'descripcion': 'Test', 
            'costo': 10, 'precio': 20, 'cantidad': 50
        }
        with patch('ventas.forms.AddProductoForm.save', side_effect=IntegrityError):
            response = self.client.post(url_add, data_force_error)
            messages = list(response.wsgi_request._messages)
            self.assertTrue(any("YA EXISTE" in str(m) for m in messages))

        url_edit = reverse('EditProduct')
        data_edit = {
            'id_producto_editar': self.producto.pk,
            'codigo': 'PROD001', 'descripcion': 'Coca Editada',
            'costo': 15, 'precio': 25, 'cantidad': 100,
            'imagen': ''
        }
        self.client.post(url_edit, data_edit)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.descripcion, "Coca Editada")

        prod_to_delete = Producto.objects.create(
            codigo="DEL001", descripcion="Para Borrar", 
            costo=1, precio=2, cantidad=1
        )
        url_delete = reverse('DeleteProduct')
        self.client.post(url_delete, {'id_producto_eliminar': prod_to_delete.pk})
        self.assertFalse(Producto.objects.filter(pk=prod_to_delete.pk).exists())

    def test_venta_ajax_autocomplete(self):
        url = reverse('AddVenta')
        data = {'action': 'autocomplete', 'term': 'Coca'}
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        json_response = response.json()
        self.assertEqual(json_response[0]['value'], 'Coca Cola')

    def test_venta_ajax_save_success(self):
        url = reverse('AddVenta')
        verts_data = {
            "products": [{"id": self.producto.id, "cantidad": 1, "precio": 20.50, "subtotal": 20.50}],
            "total": 20.50
        }
        data = {
            'action': 'save',
            'verts': json.dumps(verts_data),
            'fecha': str(date.today()),
            'id_cliente': self.cliente.id,
            'ticket': 1,
            'comentarios': 'Prueba Automática',
            'efectivo': 20.50, 'tarjeta': 0, 'transferencia': 0, 'vales': 0, 'otro': 0
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('error', response.json())

    def test_venta_ajax_errores_logicos(self):
        url = reverse('AddVenta')

        verts_data = {
            "products": [{"id": self.producto.id, "cantidad": 1, "precio": 10, "subtotal": 10}],
            "total": 10
        }
        data_fecha = {
            'action': 'save',
            'verts': json.dumps(verts_data),
            'fecha': str(date.today() + timedelta(days=1)), 
            'id_cliente': self.cliente.id,
            'efectivo': 0, 'tarjeta': 0, 'transferencia': 0, 'vales': 0, 'otro': 0,
            'ticket': 1, 'comentarios': ''
        }
        response = self.client.post(url, data_fecha)
        self.assertIn("Hoy es", response.json()['error'])

        verts_vacio = {"products": [], "total": 0}
        data_vacia = data_fecha.copy()
        data_vacia['fecha'] = str(date.today())
        data_vacia['verts'] = json.dumps(verts_vacio)
        
        response = self.client.post(url, data_vacia)
        self.assertIn("No puedes guardar una venta sin productos", response.json()['error'])

        data_pago = data_fecha.copy() 

        data_pago['fecha'] = str(date.today()) 
        data_pago['efectivo'] = 5
        
        response = self.client.post(url, data_pago)
        self.assertIn("Pago insuficiente", response.json()['error'])

        prod_no_stock = Producto.objects.create(
            codigo="NOSTOCK", descripcion="Sin Stock", 
            costo=10, precio=20, cantidad=0
        )
        
        verts_stock = {
            "products": [{"id": prod_no_stock.id, "cantidad": 10, "precio": 20, "subtotal": 200}],
            "total": 200
        }
        data_stock = data_pago.copy()
        data_stock['verts'] = json.dumps(verts_stock)
        data_stock['efectivo'] = 200
        
        response = self.client.post(url, data_stock)
        self.assertIn("Stock insuficiente", response.json()['error'])

    def test_delete_venta(self):
        url = reverse('DeleteVenta')
        self.client.post(url, {'id_producto_eliminar': self.egreso.pk})
        self.assertFalse(Egreso.objects.filter(pk=self.egreso.pk).exists())

    def test_tickets_pdf(self):
        url_ticket = reverse('print_ticket', kwargs={'sale_id': self.egreso.pk})
        response = self.client.get(url_ticket)
        self.assertEqual(response.status_code, 200)

        url_pdf = reverse('ExportPDF', kwargs={'id': self.egreso.pk, 'iva': 0})
        response = self.client.get(url_pdf)
        self.assertEqual(response.status_code, 200)

    def test_404_handler(self):
        response = self.client.get('/url-que-no-existe-absolutamente/')
        self.assertEqual(response.status_code, 404)