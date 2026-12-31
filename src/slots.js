// Mapa de "slots": o que o cartão sabe mostrar/controlar e como encontrar a entidade certa.
// tk = translation_key usada pelas integrações oficiais (Tessie, Teslemetry, Tesla Fleet)
// re = expressão para o object_id (fallback, ex.: Tesla Custom Integration / alandtse)
// kind: 'info' = métrica (aparece no carro/cabeçalho), 'action' = comando (menu e atalhos)

export const SLOTS = {
  // ---------- informação ----------
  battery:       { d: 'sensor', kind: 'info', tk: ['charge_state_usable_battery_level', 'charge_state_battery_level'], re: /(_battery(_level)?|usable_battery_level|nivel_da_bateria)$/, tm: ['usable_battery_level', 'battery_level'] },
  range:         { d: 'sensor', kind: 'info', tk: ['charge_state_battery_range', 'charge_state_est_battery_range'], re: /(_range|battery_range|autonomia_da_bateria)$/, tm: ['rated_battery_range', 'rated_battery_range_km', 'est_battery_range', 'est_battery_range_km'] },
  charging:      { d: 'sensor', kind: 'info', tk: ['charge_state_charging_state'], re: /(charging_state|_charging|a_carregar)$/, tm: ['charging_state'] },
  charge_power:  { d: 'sensor', kind: 'info', tk: ['charge_state_charger_power'], re: /(charger_power|charging_power|potencia_do_carregador)$/, tm: ['charger_power'] },
  charge_rate:   { d: 'sensor', kind: 'info', tk: ['charge_state_charge_rate'], re: /(charge_rate|charging_rate|taxa_de_carregamento)$/ },
  time_to_full:  { d: 'sensor', kind: 'info', tk: ['charge_state_minutes_to_full_charge'], re: /(minutes_to_full|time_to_full|time_charge_complete|tempo_ate_a_carga_completa)/, tm: ['time_to_full_charge'] },
  energy_added:  { d: 'sensor', kind: 'info', tk: ['charge_state_charge_energy_added'], re: /(energy_added|energia_de_carga_adicionada)$/, tm: ['charge_energy_added'] },
  cable:         { d: 'binary_sensor', kind: 'info', tk: ['charge_state_conn_charge_cable'], re: /(charge_cable|charger|cabo_de_carregamento)$/, tm: ['plugged_in'] },
  // carga rápida (Supercharger) ou normal (Wall Connector): diretamente, se a integração disser; senão pela corrente do carregador do carro
  fast_charger:  { d: 'binary_sensor', kind: 'info', tk: ['fast_charger_present'] },
  charger_type:  { d: 'sensor', kind: 'info', tk: ['charge_state_fast_charger_type'] },
  charger_current: { d: 'sensor', kind: 'info', tk: ['charge_state_charger_actual_current'], re: /(charger_actual_current|corrente_do_carregador)$/, tm: ['charger_actual_current'] },
  odometer:      { d: 'sensor', kind: 'info', tk: ['vehicle_state_odometer'], re: /(odometer|odometro)$/, tm: ['odometer'] },
  inside_temp:   { d: 'sensor', kind: 'info', tk: ['climate_state_inside_temp'], re: /(temperature_inside|inside_temp|temperatura_interior)$/, tm: ['inside_temp'] },
  outside_temp:  { d: 'sensor', kind: 'info', tk: ['climate_state_outside_temp'], re: /(temperature_outside|outside_temp|temperatura_exterior)$/, tm: ['outside_temp'] },
  tpms_fl:       { d: 'sensor', kind: 'info', tk: ['vehicle_state_tpms_pressure_fl'], re: /(tpms_front_left|tpms_pressure_fl|pneu_dianteiro_esquerdo)$/, tm: ['tpms_pressure_fl'] },
  tpms_fr:       { d: 'sensor', kind: 'info', tk: ['vehicle_state_tpms_pressure_fr'], re: /(tpms_front_right|tpms_pressure_fr|pneu_dianteiro_direito)$/, tm: ['tpms_pressure_fr'] },
  tpms_rl:       { d: 'sensor', kind: 'info', tk: ['vehicle_state_tpms_pressure_rl'], re: /(tpms_rear_left|tpms_pressure_rl|pneu_traseiro_esquerdo)$/, tm: ['tpms_pressure_rl'] },
  tpms_rr:       { d: 'sensor', kind: 'info', tk: ['vehicle_state_tpms_pressure_rr'], re: /(tpms_rear_right|tpms_pressure_rr|pneu_traseiro_direito)$/, tm: ['tpms_pressure_rr'] },
  tpms_warn_fl:  { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_tpms_soft_warning_fl'], tm: ['tpms_soft_warning_fl'] },
  tpms_warn_fr:  { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_tpms_soft_warning_fr'], tm: ['tpms_soft_warning_fr'] },
  tpms_warn_rl:  { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_tpms_soft_warning_rl'], tm: ['tpms_soft_warning_rl'] },
  tpms_warn_rr:  { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_tpms_soft_warning_rr'], tm: ['tpms_soft_warning_rr'] },
  shift:         { d: 'sensor', kind: 'info', tk: ['drive_state_shift_state'], re: /(shift_state|estado_da_caixa)$/, tm: ['shift_state'] },
  speed:         { d: 'sensor', kind: 'info', tk: ['drive_state_speed'], re: /(_speed|velocidade)$/, tm: ['speed'] },
  location:      { d: 'device_tracker', kind: 'info', tk: ['location'], re: /(location|localizacao)$/, not: /(route|rota|origin|destination)/, tm: ['location'] },
  online:        { d: 'binary_sensor', kind: 'info', tk: ['state'], re: /(_online|_status|_estado)$/ },
  user_present:  { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_is_user_present'], re: /(user_present|utilizador_presente)$/, tm: ['is_user_present'] },   // alguém dentro do carro
  update:        { d: 'update', kind: 'info', tk: ['update'], re: /(software_update|_update|atualizacao)$/, tm: ['update'] },
  door_df:       { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_df'], tm: ['driver_front_door_open'] },
  door_dr:       { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_dr'], tm: ['driver_rear_door_open'] },
  door_pf:       { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_pf'], tm: ['passenger_front_door_open'] },
  door_pr:       { d: 'binary_sensor', kind: 'info', tk: ['vehicle_state_pr'], tm: ['passenger_rear_door_open'] },

  // TeslaMate (só leitura): o estado do que noutras integrações é um comando; usado só quando não há o comando
  ro_state:      { d: 'sensor', kind: 'info', tm: ['state'] },
  ro_locked:     { d: 'binary_sensor', kind: 'info', tm: ['locked'] },   // on = destrancado
  ro_sentry:     { d: 'binary_sensor', kind: 'info', tm: ['sentry_mode'] },
  ro_climate:    { d: 'binary_sensor', kind: 'info', tm: ['is_climate_on'] },
  ro_frunk:      { d: 'binary_sensor', kind: 'info', tm: ['frunk_open'] },
  ro_trunk:      { d: 'binary_sensor', kind: 'info', tm: ['trunk_open'] },
  ro_port:       { d: 'binary_sensor', kind: 'info', tm: ['charge_port_door_open'] },
  ro_limit:      { d: 'sensor', kind: 'info', tm: ['charge_limit_soc'] },
  // ---------- ações ----------
  lock:          { d: 'lock', kind: 'action', accessControl: true, tk: ['vehicle_state_locked'], re: /(_doors|_lock|fechadura)$/, not: /(charge|cabo|cable|latch)/, icon: 'mdi:lock', iconOff: 'mdi:lock-open-variant', confirmOff: true, sec: 'security' },
  sentry:        { d: 'switch', kind: 'action', tk: ['vehicle_state_sentry_mode'], re: /(sentry_mode|modo_sentinela)$/, icon: 'mdi:shield-car', sec: 'security' },
  valet:         { d: 'switch', kind: 'action', tk: ['vehicle_state_valet_mode'], re: /(valet_mode|modo_valet)$/, icon: 'mdi:car-key', confirm: true, sec: 'security' },
  climate:       { d: 'climate', kind: 'action', tk: ['primary', 'driver_temp'], re: /(hvac_climate_system|climatizacao|_climate)$/, not: /(overheat|sobreaquecimento)/, icon: 'mdi:fan', sec: 'climate' },
  defrost:       { d: 'switch', kind: 'action', tk: ['climate_state_defrost_mode'], re: /(defrost|descongelacao)/, icon: 'mdi:car-defrost-front', sec: 'climate' },
  steering_heat: { d: 'switch', kind: 'action', tk: ['climate_state_steering_wheel_heater'], re: /(heated_steering|steering_wheel_heater|aquecedor_do_volante)$/, icon: 'mdi:steering', sec: 'climate' },
  steering_level:{ d: 'select', kind: 'action', tk: ['climate_state_steering_wheel_heat_level'], re: /(heated_steering_wheel)$/, icon: 'mdi:steering', sec: 'climate' },
  seat_fl:       { d: 'select', kind: 'action', tk: ['climate_state_seat_heater_left'], re: /(heated_seat_left|seat_heater_left|aquecedor_do_assento_esquerdo)$/, icon: 'mdi:car-seat-heater', sec: 'climate' },
  seat_fr:       { d: 'select', kind: 'action', tk: ['climate_state_seat_heater_right'], re: /(heated_seat_right|seat_heater_right|aquecedor_do_assento_direito)$/, icon: 'mdi:car-seat-heater', sec: 'climate' },
  seat_rl:       { d: 'select', kind: 'action', tk: ['climate_state_seat_heater_rear_left'], re: /(heated_seat_rear_left|seat_heater_rear_left|assento_traseiro_da_esquerda)$/, icon: 'mdi:car-seat-heater', sec: 'climate' },
  seat_rr:       { d: 'select', kind: 'action', tk: ['climate_state_seat_heater_rear_right'], re: /(heated_seat_rear_right|seat_heater_rear_right|assento_traseiro_da_direita)$/, icon: 'mdi:car-seat-heater', sec: 'climate' },
  // ventilação dos bancos da frente quando vem à parte (Tessie, Teslemetry): usada pela linha do banco (Aquecer/Ventilar), não tem linha própria
  seat_fl_cool:  { d: 'select', kind: 'info', tk: ['climate_state_seat_fan_front_left'] },
  seat_fr_cool:  { d: 'select', kind: 'info', tk: ['climate_state_seat_fan_front_right'] },
  charge:        { d: 'switch', kind: 'action', tk: ['charge_state_charging_state', 'charge_state_charge_enable_request'], re: /(_charger|_charge|_carregar)$/, icon: 'mdi:ev-station', sec: 'charging' },
  charge_port:   { d: 'cover', kind: 'action', accessControl: true, tk: ['charge_state_charge_port_door_open'], re: /(charger_door|charge_port|porta_de_carregamento)/, icon: 'mdi:ev-plug-type2', sec: 'charging' },
  charge_limit:  { d: 'number', kind: 'action', tk: ['charge_state_charge_limit_soc'], re: /(charge_limit|limite_de_carga)$/, icon: 'mdi:battery-charging-80', sec: 'charging' },
  charge_amps:   { d: 'number', kind: 'action', tk: ['charge_state_charge_current_request'], re: /(charging_amps|charge_current|corrente_de_carga)$/, icon: 'mdi:current-ac', sec: 'charging' },
  frunk:         { d: 'cover', kind: 'action', accessControl: true, tk: ['vehicle_state_ft'], re: /(frunk|bagageira_dianteira)$/, icon: 'mdi:car-select', confirm: true, sec: 'access' },
  trunk:         { d: 'cover', kind: 'action', accessControl: true, tk: ['vehicle_state_rt'], re: /(_trunk|_bagageira)$/, icon: 'mdi:car-back', confirm: true, sec: 'access' },
  windows:       { d: 'cover', kind: 'action', tk: ['windows'], re: /(windows|janelas_de_ventilacao)$/, icon: 'mdi:car-door', sec: 'access' },
  flash:         { d: 'button', kind: 'action', tk: ['flash_lights'], re: /(flash_lights|piscar_as_luzes)$/, icon: 'mdi:car-light-high', sec: 'actions' },
  honk:          { d: 'button', kind: 'action', tk: ['honk'], re: /(_horn|_honk|buzina)$/, icon: 'mdi:bullhorn', sec: 'actions' },
  wake:          { d: 'button', kind: 'action', tk: ['wake'], re: /(wake_up|_wake|acordar)$/, icon: 'mdi:sleep-off', sec: 'actions' },
  homelink:      { d: 'button', kind: 'action', tk: ['trigger_homelink', 'homelink'], re: /(homelink)$/, icon: 'mdi:garage-variant', sec: 'actions' },
  boombox:       { d: 'button', kind: 'action', tk: ['boombox'], re: /(boombox|reproduzir_peido)$/, icon: 'mdi:volume-high', sec: 'actions' },
  keyless:       { d: 'button', kind: 'action', tk: ['enable_keyless_driving'], re: /(keyless|conducao_sem_chave|remote_start)/, icon: 'mdi:key-wireless', confirm: true, sec: 'actions' },
};

// cores dos LEDs do interior no menu (além destas, há uma livre)
export const AMBIENT = ['#ffffff', '#ff3b30', '#ff8a1f', '#ffd21f', '#34d158', '#1fd6d6', '#2f7bff', '#5b45ff', '#c43bff', '#ff4fa3'];
export const SECTIONS = ['security', 'climate', 'cabin', 'charging', 'access', 'actions'];
export const DEFAULT_SHORTCUTS = ['climate', 'flash', 'honk', 'windows', 'sentry'];
export const MAX_SHORTCUTS = 6;
// comandos presos ao carro em 3D (não se repetem nos atalhos nem no menu, a não ser que se tirem do carro em access_controls)
// só do cartão, sem entidade no HA: LEDs do interior (opção ambient_light)
SLOTS.ambient = { kind: 'card', sec: 'cabin', icon: 'mdi:led-strip-variant' };
export const ACCESS_KEYS = Object.keys(SLOTS).filter(k => SLOTS[k].accessControl);
export const TAG_KEYS = ACCESS_KEYS;
export const HIDDEN_BY_DEFAULT = ['boombox', 'keyless', 'steering_level'];

export const ACTION_KEYS = Object.keys(SLOTS).filter(k => SLOTS[k].kind === 'action');

// Modelos 3D disponíveis. Para juntar um novo: pôr o .glb em dist/ e acrescentar aqui.
// paint = nome do material da pintura no .glb; length = comprimento real em metros
export const MODELS = {
  model3_highland: {
    name: 'Model 3 (2024+)', file: 'garage-for-tesla-model3-2024.glb?v=4', paint: 'Paint', length: 4.702,
    colors: ['pearl_white', 'stealth_grey', 'quicksilver', 'diamond_black', 'solid_black', 'ultra_red', 'deep_blue', 'marine_blue'],
    // modelo nosso, desenhado de raiz (models/tools/model3.py), no lugar do de terceiros que houve até à v1.18.2. O nome do ficheiro mudou
    // de propósito: com o mesmo nome, o browser podia continuar a usar o antigo guardado (quando se corrige um .glb já publicado, subir o ?v= pela mesma razão): as peças da chapa já trazem a zona no nome (Paint_frunk, Paint_frontL…)
    scene: { trimName: null, regions: { door: [.23, .46, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .42,
      anchors: { trunk: [.045, .735, .5], port: [.088, .61, .115] }, cloth: [0xaaa6a2, 0x3a3a3d], wcPortMat: 'RedLens', seatWhole: true, perf: [235, .19, .34], insert: [0xd2cec6, 0x18181a], calipers: { default: '#a4a7ab', warp: '#c4141c' }, badgeColors: { chrome: ['#f1f3f5', .20, .72], black: ['#0d0e0f', .30, .1] },   // porta de carga: na ponta lateral do farolim esquerdo (peça escura com o refletor)
      wheelSets: { photon: ['photon'], photon_bare: ['photonbare'], prismata: ['prismata'], nova: ['nova', '#d3d6da'], nova_dark: ['nova', '#7c7f85'], warp: ['warp'] } },
    // jantes e tampões vendidos com o Model 3 (2024+); o primeiro é o que aparece se não se escolher nenhum. ambient: tem LEDs no interior
    wheels: { photon: 'Photon 18″ (Premium)', photon_bare: 'Photon 18″, {bare}', prismata: 'Prismata 18″ (Standard)', nova: 'Nova 19″ (Premium)', nova_dark: 'Dark Nova 19″ (Premium)', warp: 'Warp 20″ (Performance)' }, calipers: true, closedCovers: ['prismata'], badges: ['chrome', 'black'], ambient: true,
    credit: { title: 'Model 3 (2024+)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  // modelo nosso, desenhado de raiz (models/tools/model3c.py), no lugar do de terceiros que houve até à v1.19.0. O nome do ficheiro mudou de
  // propósito, como no Model 3 (2024+); a chave é a mesma, para ninguém ter de mudar a configuração
  model3_classic: {
    name: 'Model 3 (2017–2023)', file: 'garage-for-tesla-model3-2017.glb?v=3', paint: 'Paint', length: 4.694,
    colors: ['pearl_white', 'midnight_silver', 'silver_metallic', 'solid_black', 'deep_blue', 'red_multicoat'],
    scene: { trimName: null, regions: { door: [.23, .46, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .42,
      anchors: { trunk: [.045, .735, .5], port: [.092, .61, .108] }, wcPortMat: 'RedLens',
      calipers: true, badgeColors: { chrome: ['#c4c6c9', .25, .85], black: ['#0d0e0f', .30, .1] }, wheelSets: { aero21: ['aerob'], aero: ['aero'], aero_bare: ['aerobare'], sport21: ['sportb', '#c9ccd0'], sport: ['sport', '#d3d6da'], perf: ['perf', '#d3d6da'], perf_dark: ['perf', '#4b4d51'], uber: ['uber'] }, trimColors: { black: ['#111214', .22, .2], chrome: ['#e6e8eb', .20, .78] } },
    // jantes vendidas com este modelo; o primeiro é o que aparece se não se escolher nenhum. trims: frisos dos vidros, puxadores e câmaras
    wheels: { aero21: 'Aero 18″ (2021–2023)', aero: 'Aero 18″ (2017–2020)', aero_bare: 'Aero 18″, {bare}', sport21: 'Sport 19″ (2021–2023)', sport: 'Sport 19″ (2017–2020)', uber: 'Überturbine 20″ (Performance 2021–2023)', perf: 'Performance 20″ (2018–2020)', perf_dark: 'Performance 20″ (2018–2020), {dark}' }, calipers: true, badges: ['chrome', 'black'], trims: ['black', 'chrome'],
    credit: { title: 'Model 3 (2017–2023)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  // modelo nosso, desenhado de raiz (models/tools/modely.py), no lugar do de terceiros que houve até à v1.20.0; ficheiro com nome novo, pela mesma razão do Model 3
  modely_juniper: {
    name: 'Model Y (2025+)', file: 'garage-for-tesla-modely-2025.glb?v=3', paint: 'Paint', length: 4.790,
    colors: ['pearl_white', 'stealth_grey', 'quicksilver', 'diamond_black', 'solid_black', 'ultra_red', 'glacier_blue', 'deep_blue', 'marine_blue', 'frost_blue', 'coastal_blue'],
    scene: { trimName: null, regions: { door: [.23, .46, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .42,
      anchors: { trunk: [.045, .74, .5], port: [.098, .645, .125] }, wcPortMat: 'RedLens', lightSkin: 0xd0cac4, cloth: [0x968c83, 0x3c3c40], panelDark: 0x4d4a47, ambDoors: [.17, 9, -.75, -.36],
      calipers: true, badgeColors: { black: ['#17181a', .35, 0], chrome: ['#f1f3f5', .20, .72] }, seatWhole: true, perf: [235, .19, .34], insert: [0xcac4be, 0x18181a], wheelSets: { crossflow: ['crossflow'], helix: ['helix', '#b9bcc1'], helix_dark: ['helix', '#55585d'], arachnid: ['arachnid', '#5d5f64'], aperture: ['aperture'] } },
    // jantes e tampões vendidos com este modelo; o primeiro é o que aparece se não se escolher nenhum
    wheels: { crossflow: 'Crossflow 19″ (Premium)', helix: 'Helix 2.0 20″ (Premium)', helix_dark: 'Helix 2.0 20″ (Premium), {dark}', arachnid: 'Arachnid 2.0 21″ (Performance)', aperture: 'Aperture 18″ (Standard)' }, calipers: true, closedCovers: ['crossflow', 'aperture'], badges: ['black', 'chrome'], ambient: true, lightName: 'int_zen',   // nome do interior claro neste modelo
    credit: { title: 'Model Y (2025+)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  // modelo nosso, desenhado de raiz (models/tools/modelyc.py); no lugar do de terceiros desde 28/12/2026
  // Midnight Cherry Red e Quicksilver: só os feitos em Berlim (Europa); Stealth Grey e Ultra Red: a partir de 2023/24
  modely_classic: {
    name: 'Model Y (2020–2024)', file: 'garage-for-tesla-modely-2020.glb?v=3', paint: 'Paint', length: 4.751,
    colors: ['pearl_white', 'midnight_silver', 'stealth_grey', 'quicksilver', 'solid_black', 'deep_blue', 'red_multicoat', 'ultra_red', 'midnight_cherry'],
    scene: { trimName: null, regions: { door: [.23, .46, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .42,
      anchors: { trunk: [.045, .74, .5], port: [.098, .645, .125] }, wcPortMat: 'RedLens',
      calipers: true, badgeColors: { chrome: ['#c4c6c9', .25, .85], black: ['#0d0e0f', .30, .1] }, wheelSets: { gemini: ['gemini', '#b9bcc1'], gemini_dark: ['gemini', '#5f6267'], gemini_bare: ['geminibare', '#8f9297'], induction: ['induction', '#4e5054'], uber: ['uberturbine', '#66666c'] } },
    // jantes vendidas com este modelo; o primeiro é o que aparece se não se escolher nenhum
    wheels: { gemini: 'Gemini 19″', gemini_dark: 'Gemini 19″, {dark}', gemini_bare: 'Gemini 19″, {bare}', induction: 'Induction 20″', uber: 'Überturbine 21″ (Performance)' }, calipers: true, badges: ['chrome', 'black'],
    credit: { title: 'Model Y (2020–2024)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  // modelo nosso, desenhado de raiz (models/tools/models.py), no lugar do de terceiros que houve até à v1.22.0; ficheiro com nome novo e a mesma chave, como nos outros
  models_palladium: {
    name: 'Model S (2021+)', file: 'garage-for-tesla-models-2021.glb?v=2', paint: 'Paint', length: 5.021,
    // Red Multi-Coat até 2023, Ultra Red e Stealth Grey desde 2023, Lunar Silver desde 2024, Frost Blue desde 2025 (códigos no manual de reparação da Tesla, 2021+ Model S)
    colors: ['pearl_white', 'midnight_silver', 'stealth_grey', 'lunar_silver', 'solid_black', 'deep_blue', 'frost_blue', 'red_multicoat', 'ultra_red'],
    scene: { trimName: null, regions: { door: [.23, .46, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .38,
      anchors: { trunk: [.045, .72, .5], port: [.112, .572, .092] }, wcPortMat: 'RedLens', ambDoors: [-.13, 9, -.96, -.31],
      calipers: true, wheelSets: { magnetite: ['magnetite', '#8b8e93'], velarium: ['velarium', '#777a7f'], velarium_bare: ['velariumbare', '#777a7f'], tempest: ['tempest', '#5a5d62'], arachnid: ['arachnids', '#66696e'] } },
    // jantes vendidas com este modelo; o primeiro é o que aparece se não se escolher nenhum
    wheels: { magnetite: 'Magnetite 19″ (2025+)', velarium: 'Velarium 21″ (2025+)', velarium_bare: 'Velarium 21″, {bare}', tempest: 'Tempest 19″ (2021–2025)', arachnid: 'Arachnid 21″ (2021–2025)' }, calipers: true, closedCovers: ['magnetite', 'velarium', 'tempest'], ambient: true,
    credit: { title: 'Model S (2021+)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  modelx_palladium: {
    name: 'Model X (2021+)', file: 'garage-for-tesla-modelx-2021.glb?v=2', paint: 'Paint', length: 5.057,
    // cores: as mesmas do Model S 2021+ (manual de reparação da Tesla, "Model X Palladium"); as antigas que a página também lista ficaram de fora
    colors: ['pearl_white', 'midnight_silver', 'stealth_grey', 'lunar_silver', 'solid_black', 'deep_blue', 'frost_blue', 'red_multicoat', 'ultra_red'],
    // modelo nosso, desenhado de raiz (models/tools/modelx.py), com seis lugares; seatMin: a terceira fila não aquece
    scene: { trimName: null, regions: { door: [.22, .45, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .39, seatMin: .235, seatRow: true, seatWhole: true,
      anchors: { trunk: [.035, .755, .5], port: [.078, .572, .105] }, wcPortMat: 'RedLens', ambDoors: [-.15, 9, -1.30, -.50],
      calipers: true, wheelSets: { cyberstream: ['cyberstream', '#5a5d62'], turbine: ['turbine', '#5a5d62'], perihelix: ['perihelix', '#6d7075'], perihelix_bare: ['perihelixbare', '#6d7075'], machina: ['machina', '#66696e'] } },
    wheels: { cyberstream: 'Cyberstream 20″ (2021–2025)', turbine: 'Turbine 22″ (2021–2025)', perihelix: 'Perihelix 20″ (2025+)', perihelix_bare: 'Perihelix 20″, {bare}', machina: 'Machina 22″ (2025+)' }, calipers: true, ambient: true,
    credit: { title: 'Model X (2021+)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  modelx_classic: {
    name: 'Model X (2016–2020)', file: 'garage-for-tesla-modelx-2016.glb?v=2', paint: 'Paint', length: 5.037,
    // cores: manual de reparação da Tesla "2015-2020 Model X"; Titanium só 2016–2017
    colors: ['pearl_white', 'midnight_silver', 'silver_metallic', 'titanium', 'solid_black', 'obsidian_black', 'deep_blue', 'red_multicoat'],
    // modelo nosso, desenhado de raiz (models/tools/modelxc.py), com seis lugares; seatMin: a terceira fila não aquece
    scene: { trimName: null, regions: { door: [.22, .45, .70], frunkX: .72, trunkX: .17 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .39, seatMin: .235, seatRow: true, seatWhole: true,
      anchors: { trunk: [.035, .755, .5], port: [.078, .572, .105] }, wcPortMat: 'RedLens',
      calipers: true, wheelSets: { slipstream: ['slipstream', '#c2c5c9'], slipstream_carbon: ['slipstream', '#4b4c50'], helix: ['helix', '#c2c5c9'], turbine_silver: ['turbinex', '#c2c5c9'], turbine_black: ['turbinex', '#232426'] } },
    wheels: { slipstream: 'Slipstream 20″', slipstream_carbon: 'Slipstream 20″ Sonic Carbon', helix: 'Helix 20″', turbine_silver: 'Turbine 22″', turbine_black: 'Turbine 22″ Onyx Black' }, calipers: true,
    credit: { title: 'Model X (2016–2020)', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
  cybertruck: {
    name: 'Cybertruck', file: 'garage-for-tesla-cybertruck.glb', paint: 'Paint', length: 5.645,
    colors: ['stainless_steel'],   // de fábrica só há aço inoxidável (o preto e o branco são películas)
    // modelo nosso, desenhado de raiz (models/tools/cybertruck.py): as peças da chapa já trazem a zona no nome (Paint_frunk, Paint_frontL…)
    // porta de carga: na moldura da cava de trás, do lado do condutor (peça PortDoor)
    scene: { sentryAbove: .45, trimName: null, regions: { door: [.367, .539, .732], frunkX: .8, trunkX: .1 }, steer: { mat: 'Yoke', box: [0, 1, 0, 1, 0, 1], min: 1 }, seatSplit: .45,   // o encosto de cabeça da frente é uma peça à parte (centro a .477); o assento de trás tem o centro a .42
      anchors: { lock: [.578, 1, .5], frunk: [.93, .62, .5], trunk: [.06, .725, .5], port: [.164, .552, .06] }, wcPortMat: 'PortDoor', headGlow: [.965, .565, .15] },
    credit: { title: 'Cybertruck', author: 'Garage for Tesla', url: 'https://github.com/diogopires21-alt/garage-for-tesla', license: 'CC BY-NC-ND 4.0', licenseUrl: 'https://creativecommons.org/licenses/by-nc-nd/4.0/' },
  },
};
export const DEFAULT_MODEL = 'model3_highland';

// Todas as cores (aprox.); cada modelo lista em MODELS[...].colors só as que existiram para ele. paint: cor da pintura; m/r: metalizado/rugosidade
export const COLORS = {
  pearl_white:   { hex: '#eceef0', m: .08, r: .22, light: true },
  stealth_grey:  { hex: '#43464b', m: .45, r: .25 },
  quicksilver:   { hex: '#9da1a6', m: .70, r: .20, light: true },
  diamond_black: { hex: '#18191c', m: .55, r: .18 },
  solid_black:   { hex: '#111214', m: .15, r: .16 },
  ultra_red:     { hex: '#a3121c', m: .35, r: .2, vivid: true },
  red_multicoat: { hex: '#8c0f17', m: .35, r: .2, vivid: true },
  midnight_silver: { hex: '#50545a', m: .60, r: .22 },
  midnight_cherry: { hex: '#4a0c16', m: .55, r: .2, vivid: true },
  obsidian_black: { hex: '#1b1c1f', m: .65, r: .18 },
  titanium:      { hex: '#968f87', m: .65, r: .22, light: true },
  silver_metallic: { hex: '#b1b5b9', m: .75, r: .20, light: true },
  glacier_blue:  { hex: '#aebfcb', m: .25, r: .24, light: true },
  frost_blue:    { hex: '#8fa8bd', m: .60, r: .20, light: true },
  lunar_silver:  { hex: '#b9bbbd', m: .70, r: .20, light: true },
  coastal_blue:  { hex: '#2f5f9a', m: .55, r: .22, vivid: true },
  deep_blue:     { hex: '#1f3b6c', m: .55, r: .22, vivid: true },
  marine_blue:   { hex: '#2b507c', m: .50, r: .22, vivid: true },
  stainless_steel: { hex: '#adaeae', m: 1, r: .27, coat: 0, steel: true, light: true },   // aço escovado, sem verniz
};

// Cores das pinças dos travões, à escolha no editor (todos menos a Cybertruck). 'stock' (de origem) segue a jante; 'custom' usa caliper_color
export const CALIPERS = { red: '#c4141c', orange: '#e2570f', yellow: '#e8b90c', green: '#1f8a3b', blue: '#1659c7', purple: '#6a2bb0', pink: '#e0488f', white: '#e9eaeb', silver: '#a4a7ab', black: '#17181a' };
// cor da configuração: nome da lista, #rrggbb, ou [r, g, b] do seletor de cor do HA. '' = de origem
export function caliperColor(c) {
  const v = c.calipers; if (!v || v === 'stock') return '';
  if (v === 'custom') { const k = c.caliper_color; return Array.isArray(k) && k.length === 3 ? '#' + k.map(n => Math.max(0, Math.min(255, Math.round(+n || 0))).toString(16).padStart(2, '0')).join('') : CALIPERS.red; }
  return CALIPERS[v] || (/^#[0-9a-f]{6}$/i.test(v) ? v : '');
}

// Integração de cada dispositivo (pela plataforma das entidades dele)
const slug = x => String(x || '').toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
const devEnts = (hass, id) => Object.values((hass && hass.entities) || {}).filter(e => e.device_id === id);
// TeslaMate: carro "Tesla" criado por MQTT (descoberta automática ou o YAML antigo), sensores sensor.tesla_<nome>
export function isTeslaMate(hass, deviceId) {
  const ents = devEnts(hass, deviceId);
  return ents.some(e => e.platform === 'mqtt') && ents.some(e => /_(since|healthy|display_name|usable_battery_level)(_\d+)?$/.test(e.entity_id));
}
const PLATFORMS = { tessie: 'Tessie', teslemetry: 'Teslemetry', tesla_fleet: 'Tesla Fleet', tesla_custom: 'Tesla Custom', mqtt: 'MQTT' };
export function integrationName(hass, deviceId) {
  if (!deviceId) return '';
  if (isTeslaMate(hass, deviceId)) return 'TeslaMate';
  const p = devEnts(hass, deviceId).map(e => e.platform).find(Boolean);
  return p ? PLATFORMS[p] || p : '';
}

// Encontra a entidade de cada slot num dispositivo
export function detectEntities(hass, deviceId) {
  const out = {};
  if (!hass || !hass.entities || !deviceId) return out;
  const ents = devEnts(hass, deviceId);
  if (isTeslaMate(hass, deviceId)) {
    // nomes do TeslaMate: tesla_<nome> (ou <nome do carro>_<nome>), _2, _3… quando há mais de um carro
    const d = hass.devices && hass.devices[deviceId], pre = [...new Set(['tesla', slug(d && d.name_by_user), slug(d && d.name)].filter(Boolean))];
    for (const [key, s] of Object.entries(SLOTS)) {
      if (!s.tm) continue;
      const dom = ents.filter(e => e.entity_id.split('.')[0] === s.d);
      for (const n of s.tm) {
        const re = new RegExp(`^(${pre.join('|')})_${n}(_\\d+)?$`);
        const hit = dom.find(e => re.test(e.entity_id.split('.')[1]));
        if (hit) { out[key] = hit.entity_id; break; }
      }
    }
    return out;
  }
  for (const [key, s] of Object.entries(SLOTS)) {
    if (!s.tk && !s.re) continue;
    const dom = ents.filter(e => e.entity_id.split('.')[0] === s.d);
    let hit = s.tk && dom.find(e => s.tk.includes(e.translation_key));
    if (!hit && s.re) {
      hit = dom.find(e => {
        const oid = e.entity_id.split('.')[1];
        return s.re.test(oid) && !(s.not && s.not.test(oid));
      });
    }
    if (hit) out[key] = hit.entity_id;
  }
  return out;
}

// Wall Connector: o painel que abre ao tocar no carregador 3D (como o separador "Garagem" do dashboard do Diogo, 10/12/2026).
// [chave, translation_key, object_id, ícone]. Integração "Tesla Wall Connector" (local) ou, sem ela, o Wall Connector do Tessie/Teslemetry/Tesla Fleet.
export const WC_ROWS = [
  ['session', /^session_energy_wh$/, /_session_energy$/, 'mdi:battery-charging-high'],
  ['total', /^energy_kwh$/i, /wall_connector_(lifetime_)?energy$/, 'mdi:home-battery'],
  ['t_pcb', /^pcba_temp_c$/, /_pcb_temperature$/, 'mdi:thermometer'],
  ['t_handle', /^handle_temp_c$/, /_handle_temperature$/, 'mdi:ev-plug-type2'],
  ['t_mcu', /^mcu_temp_c$/, /_mcu_temperature$/, 'mdi:chip'],
  ['cur_a', /^current_a_a$/, /_phase_a_current$/, 'mdi:current-ac'], ['cur_b', /^current_b_a$/, /_phase_b_current$/, 'mdi:current-ac'], ['cur_c', /^current_c_a$/, /_phase_c_current$/, 'mdi:current-ac'],
  ['volt_a', /^voltage_a_v$/, /_phase_a_voltage$/, 'mdi:sine-wave'], ['volt_b', /^voltage_b_v$/, /_phase_b_voltage$/, 'mdi:sine-wave'], ['volt_c', /^voltage_c_v$/, /_phase_c_voltage$/, 'mdi:sine-wave'],
  ['power', /^wall_connector_power$/, null, 'mdi:flash'],
];
// wanted: entidade indicada à mão em entities: wall_connector (escolhe o aparelho quando há mais de um)
export function findWallConnector(hass, wanted) {
  const all = Object.values((hass && hass.entities) || {}), wd = wanted && hass.entities && hass.entities[wanted];
  const isSensor = e => e.entity_id.startsWith('sensor.');
  const hit = all.find(e => isSensor(e) && e.platform === 'tesla_wall_connector') || all.find(e => isSensor(e) && /^wall_connector_(power|state)$/.test(e.translation_key || ''));
  const dev = (wd && wd.device_id) || (hit && hit.device_id);
  if (!dev) return null;
  const ents = all.filter(e => e.device_id === dev && isSensor(e));
  const find = (tk, re) => (ents.find(e => tk.test(e.translation_key || '')) || (re && ents.find(e => re.test(e.entity_id))) || {}).entity_id;
  const rows = {};
  for (const [k, tk, re] of WC_ROWS) { const id = find(tk, re); if (id) rows[k] = id; }
  const status = find(/^(status|wall_connector_state)$/, /_status$/);
  return status || Object.keys(rows).length ? { status, rows } : null;
}

// Primeiro carro Tesla no HA (para funcionar sem configuração)
export function findTeslaVehicle(hass) {
  if (!hass || !hass.devices) return null;
  const devs = Object.values(hass.devices).filter(d => /tesla/i.test(d.manufacturer || '') && !/wall|powerwall|gateway|energy|connector/i.test(d.model || ''));
  const ents = Object.values(hass.entities || {});
  const isCar = d => ents.some(e => e.device_id === d.id && (e.entity_id.startsWith('lock.') || e.entity_id.startsWith('climate.')));
  // sem carro com comandos: o carro do TeslaMate (só leitura)
  const car = devs.find(isCar) || devs.find(d => isTeslaMate(hass, d.id)) || null;
  return car ? car.id : null;
}
