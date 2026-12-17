from datetime import timedelta
from odoo import api,fields, models
from odoo.exceptions import UserError


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Property Offer"
    _order ="price desc"

    # Constraints
    _check_price = models.Constraint(
        "CHECK( price > 0)",
        "The offer price must be strictly positive"
    )


    # Fields
    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused"),
        ],
        copy=False,
    )
    partner_id = fields.Many2one("res.partner", string="Partner", required=True)
    property_id = fields.Many2one("estate.property", string="Property", required=True)
    validity = fields.Integer(default=7, string="Validity (days)")
    date_deadline = fields.Date(
            compute="_compute_date_deadline",
            inverse="_inverse_date_deadline",
            string="Deadline",
        )
    property_type_id = fields.Many2one(
        related="property_id.property_type_id",
        store=True,
    )
    
    
    # Methods
       
    @api.depends("create_date", "validity")
    def _compute_date_deadline(self):
            for record in self:
                fecha_base = record.create_date.date() if record.create_date else fields.Date.today()
                record.date_deadline = fecha_base + timedelta(days=record.validity)
    
    def _inverse_date_deadline(self):
            for record in self:
                fecha_base = record.create_date.date() if record.create_date else fields.Date.today()
                record.validity = (record.date_deadline - fecha_base).days
                
    def action_accept(self):
            for record in self:
                others_accepted = (record.property_id.offer_ids - record).filtered(
                    lambda offer : offer.status == "accepted"
                )
                if others_accepted:
                    raise UserError("Another offer has already been accepted for this property.")
                record.status = "accepted"
                record.property_id.selling_price = record.price
                record.property_id.buyer_id = record.partner_id
                
    def action_refuse(self):
        for record in self:
            record.status = "refused"
        return True