# 20261204_opa2356_cgr201_to_icepi_adc_ground_lead_unplugged_do_not_use

Do not use. First try of the CGR-201 -> OPA2356 stage -> Icepi Zero ADC sweep (stage_runs row 20261204_opa2356_cgr201_to_icepi_adc),
4 Dec 2026, about 15:00. A ground lead on the bench had come unplugged (found by Sorin). From 75 s on, as soon as the stage
output left its -2.5 V rail, the output swung rail to rail (CH1 sd about 2 V, input CH2 sd about 0.5 V, ADC sd about 72 codes),
so the means are not the transfer line. Stopped by Claude after 97 of 350 points (process killed, so no frames.npz).
points.csv holds the 97 points; the sweep log is next to it. Rerun under the original tag after the lead was replaced.
