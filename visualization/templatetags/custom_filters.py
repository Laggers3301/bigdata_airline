from django import template

register = template.Library()

@register.filter
def get_attribute(obj, attr_name):
    """
    在模板中通过变量名获取对象的属性值。
    用法: {{ my_object|get_attribute:variable_containing_attr_name }}
    """
    return getattr(obj, attr_name, None) 