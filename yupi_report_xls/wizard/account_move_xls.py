# -*- coding: utf-8 -*-
import base64
from io import BytesIO
import xlsxwriter
from odoo import models, fields, _

class AccountMoveXls(models.TransientModel):
    _name = 'account.move.xls'
    _description = _('AccountMoveXls')

    archivo = fields.Binary(string=_("Out binary file"))
    nombre_archivo = fields.Char(string=_("Out file"))
    html_color_cabecera = fields.Char(
        string="Color de fondo",
        help="Aquí puedes establecer un índice de color HTML específico (por ejemplo, #ff0000) para mostrar el color si el tipo de atributo es 'Color'.",
    )
    html_color_letra = fields.Char(
        string="Color de letra",
        default="#000000",
        help="Aqui puedes establecer un índice de color HTML específico (por ejemplo, #ff0000) para mostrar el color si el tipo de atributo es 'Color'.",
    )
    estado_pago = fields.Selection(
        [
            ("not_paid", "Sin pagar"),
            ("in_payment", "En proceso de pago"),
            ("paid", "Pagado"),
            ("partial", "Pagado parcialmente"),
            ("reversed", "Revertido"),
            ("blocked", "Bloqueado"),
            ("invoicing_legacy", "Sistema anterior de facturación"),
            ("draft", "Borrador"),
            ("cancel", "Cancelado"),
        ],
        string="Estado de Pago",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Compañía",
        default=lambda self: self.env.company,
    )

    def insertar_img(self):
        logo = self.company_id.logo
        logo_data = base64.b64decode(logo)
        logo_path = '/tmp/logo.png'
        with open(logo_path, 'wb') as f:
            f.write(logo_data)
        return logo_path

    def show_ir_actions(self):
        return {
            "type": "ir.actions.act_window",
            "name": "Reporte de Factura",
            "res_model": "account.move.xls",
            "target": "new",
            "view_mode": "form",
            "res_id": self.id,
        }

    def generar_reporte(self):
        file_data = BytesIO()
        workbook = xlsxwriter.Workbook(file_data, {"default_date_format": "dd/mm/yyyy"})
        # Define formats
        formato_cabecera = workbook.add_format(
            {
                "bold": True,
                "align": "center",
                "valign": "vcenter",
                "border": 1,
                "text_wrap": True,
                "bg_color": self.html_color_cabecera,
                "font_color": self.html_color_letra,
            }
        )
        formato_cuerpo = workbook.add_format(
            {
                "size": 8,
            }
        )
        # Create a worksheet
        worksheet = workbook.add_worksheet("report")
        # Adjust column widths
        worksheet.set_column("A:CX", 15)
        # Set row heights for rows 13 and 14
        worksheet.set_row(0, 20)  # 0-indexed, so 12 corresponds to row 13
        worksheet.set_row(1, 20)  # 0-indexed, so 12 corresponds to row 13
        worksheet.set_row(2, 20)  # 0-indexed, so 13 corresponds to row 14
        # congelar paneles en la fila 7 y columa 1
        worksheet.freeze_panes(7, 1)
        # Insert an image            
        worksheet.insert_image('A1:D2', self.insertar_img(), {'x_scale': 0.5, 'y_scale': 0.5})
        # Define la lista de columnas
        columns = [
            {"range": "A5:M5", "label": "REPORTE DE FACTURA", "type": "merge"},
            {"range": "A6:A7", "label": "ITEMS", "type": "merge"},
            {"range": "B6:D6", "label": "DATOS DEL CLIENTE", "type": "merge"},
            {"range": "A7", "label": "Item", "type": "write"},
            {"range": "B7", "label": "Partner", "type": "write"},
            {"range": "C7", "label": "Tipo de identificación", "type": "write"},
            {"range": "D7", "label": "VAT", "type": "write"},
            {"range": "E6:M6", "label": "DATOS DE FACTURA", "type": "merge"},
            {"range": "E7", "label": "Número", "type": "write"},
            {"range": "F7", "label": "Fecha", "type": "write"},
            {"range": "G7", "label": "Fecha de vencimiento", "type": "write"},
            {"range": "H7", "label": "Moneda", "type": "write"},
            {"range": "I7", "label": "Subtotal", "type": "write"},
            {"range": "J7", "label": "Total", "type": "write"},
            {"range": "K7", "label": "Estado de pago", "type": "write"},
            {"range": "L7", "label": "Vendedor", "type": "write"},
            {"range": "M7", "label": "Equipo de venta", "type": "write"},
        ]
        # Itera sobre la lista de columnas y genera las llamadas a merge_range y write
        for col in columns:
            if col["type"] == "merge":
                worksheet.merge_range(col["range"], col["label"], formato_cabecera)
            elif col["type"] == "write":
                worksheet.write(col["range"], col["label"], formato_cabecera)
        dominio = [("status_in_payment", "=", self.estado_pago)] if self.estado_pago else []
        dominio = dominio + [('move_type', 'in', ['out_invoice', 'out_refund']), ('company_id', '=', self.company_id.id)]
        account_move_ids = self.env["account.move"].search([])
        row = 7
        items = 0
        for account in account_move_ids.filtered_domain(dominio):
            items += 1
            # worksheet.write(row, 0, items, formato_cuerpo)
            columns = [
                ("items", items or ""),
                ("nombre", account.partner_id.name or ""),
                ("tipo_identificacion", account.partner_id.l10n_latam_identification_type_id.name or ""),
                ("vat", account.partner_id.vat or ""),
                ("numero", account.name or ""),
                ("fecha", account.date or ""),
                ("fecha_vencimiento", account.invoice_date_due or ""),
                ("moneda", account.currency_id.name or ""),
                ("subtotal", account.amount_untaxed or ""),
                ("total", account.amount_total or ""),
                ("estado", account.status_in_payment ),
                ("vendedor", account.invoice_user_id.name or ""),
                ("equipo_venta", account.team_id.name),
            ]
            for col, value in enumerate(columns, start=0):
                worksheet.write(row, col, value[1], formato_cuerpo)
            row += 1
        workbook.close()
        file_data.seek(0)
        self.nombre_archivo = "{}.xlsx".format("Reporte de Factura")
        self.archivo = base64.encodebytes(file_data.read()).decode()
        return self.show_ir_actions()


        