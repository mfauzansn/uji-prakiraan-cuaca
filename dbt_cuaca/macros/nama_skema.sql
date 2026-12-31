{# Skema dipakai apa adanya (staging, marts, seeds), tanpa awalan nama target. #}
{% macro generate_schema_name(custom_schema_name, node) -%}
  {{ custom_schema_name if custom_schema_name else target.schema }}
{%- endmacro %}

{# Satu baris per kombinasi kolom. #}
{% test unique_kombinasi(model, kolom) %}
select {{ kolom | join(', ') }}, count(*) as jumlah
from {{ model }}
group by {{ kolom | join(', ') }}
having count(*) > 1
{% endtest %}
