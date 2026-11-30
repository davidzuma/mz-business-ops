<!--
Plantilla de email de shortlist (español). Uso:

- Rellenar cada {{placeholder}} desde data/candidates/candidates_master.csv + la shortlist aprobada.
- Usar solo tarifas de cliente (client_rate_eur). Nunca incluir hourly_rate_eur, cifras de coste
  ni nombres completos — los perfiles van anonimizados como "Perfil 1/2/3" hasta que el cliente
  confirme interés.
- Mantener exactamente tres bloques de perfil; si la shortlist es distinta, ajustar el número.
- Los borradores van en data/emails/. Nada se envía sin confirmación humana explícita.
-->

**Asunto:** Perfiles disponibles — {{headcount}}× {{role_title}}

Hola {{client_name}},

Para vuestra necesidad de **{{headcount}} perfiles de {{role_title}}**, os propongo tres perfiles disponibles, listos para incorporación:

**Perfil 1 — {{profile_1_title}} — {{profile_1_rate}} €/h**

{{profile_1_description}}

**Perfil 2 — {{profile_2_title}} — {{profile_2_rate}} €/h**

{{profile_2_description}}

**Perfil 3 — {{profile_3_title}} — {{profile_3_rate}} €/h**

{{profile_3_description}}


**Condiciones:**

- Como siempre, periodo de prueba sin coste: si el recurso no os encaja, no emitimos factura.
- Los tres perfiles están en España y con disponibilidad para empezar en cuanto se confirme el proyecto.

Si os encajan, os mando los CVs completos y coordinamos entrevistas esta misma semana.

Un saludo,

--

{{sender_name}}

MZtech
Calle Ferrocarril, local 2, 29100, Málaga
+34 691268378
https://mztech.es/
https://www.linkedin.com/company/mztech-solutions
