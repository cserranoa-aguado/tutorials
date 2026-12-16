from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Property Type"
    
    # Constraints
    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "The property type name must be unique.",
    )
    
    # Fields
    name = fields.Char(required=True)