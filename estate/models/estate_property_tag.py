from odoo import fields,models

class EstatePropertyTag(models.Model):
    _name = "estate.property.tag"
    _description = "Estate Property Tag"
    
    # Constraints
    _unique_name = models.Constraint(
        "UNIQUE(name)",
        "The property tag name must be unique.",
    )
    
    # Fields
    name = fields.Char(required=True)
