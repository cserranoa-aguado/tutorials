from odoo import api,fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Property Type"
    _order = "sequence, name"
        
    # Constraints
    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "The property type name must be unique.",
    )
    
    # Fields
    name = fields.Char(required=True)
    sequence = fields.Integer("Sequence", default=1, help="Used to order types. Lower is better.")
    property_ids = fields.One2many("estate.property", "property_type_id", string="Properties")
    offer_ids = fields.One2many("estate.property.offer","property_type_id",string="Properties")
    offer_count = fields.Integer(compute="_compute_offer_count",string="Offers")  
    
    
    #   Methods
    @api.depends("offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.offer_ids)