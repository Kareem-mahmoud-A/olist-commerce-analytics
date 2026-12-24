{#
  Use the custom schema name exactly as written instead of prefixing it with the
  target schema, so the warehouse layout is predictable for the API and the app:
  raw / staging / intermediate / marts.
#}
{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
