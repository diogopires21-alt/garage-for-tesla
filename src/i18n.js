const STR = {
  en: {
    sc_climate: 'Climate', sc_windows: 'Windows', sec_security: 'Security', sec_climate: 'Climate', sec_charging: 'Charging', sec_access: 'Doors & windows', sec_actions: 'Quick actions',
    lock: 'Doors', sentry: 'Sentry Mode', valet: 'Valet Mode', climate: 'Climate', defrost: 'Defrost', steering_heat: 'Heated steering wheel', steering_level: 'Steering wheel heat',
    seat_fl: 'Driver seat', seat_fr: 'Passenger seat', seat_rl: 'Rear left seat', seat_rr: 'Rear right seat',
    charge: 'Charging', charge_port: 'Charge port', charge_limit: 'Charge limit', charge_amps: 'Charge current',
    frunk: 'Frunk', trunk: 'Trunk', windows: 'Vent windows', flash: 'Flash', honk: 'Honk', wake: 'Wake up', homelink: 'HomeLink', boombox: 'Boombox', keyless: 'Keyless driving',
    locked: 'Locked', unlocked: 'Unlocked', on: 'On', off: 'Off', open: 'Open', closed: 'Closed', vented: 'Vented',
    s_open: 'Open', s_close: 'Close', s_vent: 'Vent', s_unlock: 'Unlock', s_lock: 'Lock', press: 'Run',
    parked: 'Parked', driving: 'Driving', charging_s: 'Charging', plugged: 'Plugged in', complete: 'Charge complete', asleep: 'Asleep', offline: 'Offline', home: 'Home', away: 'Away',
    until: 'until', left: 'left', inside: 'Inside', outside: 'Outside', odometer: 'Odometer', tyres: 'Tyres',
    confirm: 'Confirm', cancel: 'Cancel', close: 'Close', confirm_q: 'Are you sure?',
    m_lock: 'Anyone next to the car will be able to open it.', m_frunk: 'The frunk has to be closed by hand.', m_trunk: '', v_unlock: 'Unlock', v_open: 'Open', v_ok: 'Confirm', v_enable: 'Enable', c_lock: 'Unlock the car?', c_frunk: 'Open the frunk?', c_trunk: 'Open the trunk?', c_valet: 'Change Valet Mode?', c_keyless: 'Enable keyless driving?',
    door_open: 'door open', doors_open: 'doors open', update: 'Software update available', no_car: 'No Tesla found. Pick your car in the card settings.',
    model_credit: '3D model', failed: 'Command failed', hand_trunk: 'The trunk has to be closed by hand.', seat_heat: 'Heat', seat_cool: 'Ventilate', seat_mode: 'Heat or ventilate', done_ok: 'Done', temp: 'Temperature',
    s_off: 'Off', s_low: 'Low', s_med: 'Medium', s_high: 'High', amps: 'A',
    ed_device: 'Car', ed_car_model: '3D model', ed_interior: 'Interior', int_white: 'White', int_black: 'Black', ed_name: 'Name (optional)', ed_color: 'Paint colour', ed_theme: 'Theme', ed_shortcuts: 'Shortcuts (bottom row)', ed_menu: 'Controls in the menu',
    ed_teslamate: 'TeslaMate data (optional)', ed_teslamate_help: 'Battery, charging, doors and tyres come from TeslaMate, which updates more often. The buttons still use the car above.', ed_auto_car: 'Found automatically', ed_readonly: 'read only, no buttons',
    ed_drive_side: 'Steering wheel', ds_lhd: 'Left-hand drive', ds_rhd: 'Right-hand drive', ed_drive_side_help: 'Right-hand drive (UK, Australia, Japan…) puts the driver\'s seat and doors on the right.',
    ed_charger: 'Charger next to the car', wc_plugged: 'Only while plugged in', wc_always: 'Always', wc_off: 'Never',
    ed_charger_help: 'Wall Connector when charging at a normal (AC) charger, Supercharger when fast charging. "Always" also shows the Wall Connector, with the cable coiled, when the car is unplugged.',
    ed_auto: 'Follow Home Assistant', ed_light: 'Light', ed_dark: 'Dark', ed_height: 'Height (optional, e.g. 720px)', ed_feedback: 'Show "Suggest an idea" and "Report a problem"', fb_idea: 'Suggest an idea', fb_bug: 'Report a problem',
    pearl_white: 'Pearl White', stealth_grey: 'Stealth Grey', quicksilver: 'Quicksilver', diamond_black: 'Diamond Black', solid_black: 'Solid Black', ultra_red: 'Ultra Red', deep_blue: 'Deep Blue', marine_blue: 'Marine Blue', red_multicoat: 'Red Multi-Coat', midnight_silver: 'Midnight Silver', silver_metallic: 'Silver Metallic', glacier_blue: 'Glacier Blue', frost_blue: 'Frost Blue', lunar_silver: 'Lunar Silver', coastal_blue: 'Coastal Blue', midnight_cherry: 'Midnight Cherry Red',
    menu_title: 'Controls', not_affiliated: 'Not affiliated with Tesla, Inc.', off_short: 'Off',
    menu_edit: 'Reorder', menu_done: 'Done', menu_reset: 'Reset', menu_drag: 'Drag to reorder',
    wc_session: 'Last session', wc_total: 'Total', wc_t_pcb: 'Board temperature', wc_t_handle: 'Handle temperature', wc_t_mcu: 'Processor temperature', wc_cur: 'Current', wc_volt: 'Voltage', wc_power: 'Power',
  },
  pt: {
    sc_climate: 'Clima', sc_windows: 'Janelas', sec_security: 'Segurança', sec_climate: 'Clima', sec_charging: 'Carregamento', sec_access: 'Portas e janelas', sec_actions: 'Ações rápidas',
    lock: 'Portas', sentry: 'Modo Sentinela', valet: 'Modo Valet', climate: 'Climatização', defrost: 'Descongelar', steering_heat: 'Volante aquecido', steering_level: 'Aquecimento do volante',
    seat_fl: 'Banco do condutor', seat_fr: 'Banco do passageiro', seat_rl: 'Banco traseiro esq.', seat_rr: 'Banco traseiro dir.',
    charge: 'Carregamento', charge_port: 'Porta de carga', charge_limit: 'Limite de carga', charge_amps: 'Corrente de carga',
    frunk: 'Frunk', trunk: 'Bagageira', windows: 'Ventilar janelas', flash: 'Luzes', honk: 'Buzina', wake: 'Acordar', homelink: 'HomeLink', boombox: 'Boombox', keyless: 'Condução sem chave',
    locked: 'Trancado', unlocked: 'Destrancado', on: 'Ligado', off: 'Desligado', open: 'Aberto', closed: 'Fechado', vented: 'Ventiladas',
    s_open: 'Abrir', s_close: 'Fechar', s_vent: 'Ventilar', s_unlock: 'Destrancar', s_lock: 'Trancar', press: 'Executar',
    parked: 'Estacionado', driving: 'A conduzir', charging_s: 'A carregar', plugged: 'Cabo ligado', complete: 'Carga concluída', asleep: 'A dormir', offline: 'Sem ligação', home: 'Em casa', away: 'Fora de casa',
    until: 'até', left: 'restantes', inside: 'Dentro', outside: 'Fora', odometer: 'Odómetro', tyres: 'Pneus',
    confirm: 'Confirmar', cancel: 'Cancelar', close: 'Fechar', confirm_q: 'Tens a certeza?',
    m_lock: 'Qualquer pessoa junto ao carro o pode abrir.', m_frunk: 'O frunk tem de ser fechado à mão.', m_trunk: '', v_unlock: 'Destrancar', v_open: 'Abrir', v_ok: 'Confirmar', v_enable: 'Ativar', c_lock: 'Destrancar o carro?', c_frunk: 'Abrir o frunk?', c_trunk: 'Abrir a bagageira?', c_valet: 'Mudar o Modo Valet?', c_keyless: 'Ativar a condução sem chave?',
    door_open: 'porta aberta', doors_open: 'portas abertas', update: 'Há uma atualização de software', no_car: 'Não encontrei nenhum Tesla. Escolhe o carro nas definições do cartão.',
    model_credit: 'Modelo 3D', failed: 'O comando falhou', hand_trunk: 'A bagageira tem de ser fechada à mão.', seat_heat: 'Aquecer', seat_cool: 'Ventilar', seat_mode: 'Aquecer ou ventilar', done_ok: 'Feito', temp: 'Temperatura',
    s_off: 'Desligado', s_low: 'Baixo', s_med: 'Médio', s_high: 'Alto', amps: 'A',
    ed_device: 'Carro', ed_car_model: 'Modelo 3D', ed_interior: 'Interior', int_white: 'Branco', int_black: 'Preto', ed_name: 'Nome (opcional)', ed_color: 'Cor da pintura', ed_theme: 'Tema', ed_shortcuts: 'Atalhos (fila de baixo)', ed_menu: 'Controlos no menu',
    ed_teslamate: 'Dados do TeslaMate (opcional)', ed_teslamate_help: 'A bateria, a carga, as portas e os pneus passam a vir do TeslaMate, que atualiza mais vezes. Os botões continuam a usar o carro acima.', ed_auto_car: 'Encontrado sozinho', ed_readonly: 'só leitura, sem botões',
    ed_drive_side: 'Volante', ds_lhd: 'À esquerda', ds_rhd: 'À direita', ed_drive_side_help: 'Com o volante à direita (Reino Unido, Austrália, Japão…), o banco e as portas do condutor ficam do lado direito.',
    ed_charger: 'Carregador ao lado do carro', wc_plugged: 'Só com o cabo ligado', wc_always: 'Sempre', wc_off: 'Nunca',
    ed_charger_help: 'Wall Connector nas cargas normais e Supercharger nas cargas rápidas. "Sempre" mostra também o Wall Connector, com o cabo enrolado, quando o carro não está ligado.',
    ed_auto: 'Igual ao Home Assistant', ed_light: 'Claro', ed_dark: 'Escuro', ed_height: 'Altura (opcional, ex.: 720px)', ed_feedback: 'Mostrar "Dar sugestão" e "Reportar problema"', fb_idea: 'Dar sugestão', fb_bug: 'Reportar problema',
    pearl_white: 'Branco Pérola', stealth_grey: 'Cinzento Stealth', quicksilver: 'Quicksilver', diamond_black: 'Preto Diamante', solid_black: 'Preto Sólido', ultra_red: 'Vermelho Ultra', deep_blue: 'Azul Profundo', marine_blue: 'Azul Marinho', red_multicoat: 'Vermelho Multicamada', midnight_silver: 'Prateado Meia-Noite', silver_metallic: 'Prateado Metalizado', glacier_blue: 'Azul Glaciar', frost_blue: 'Azul Gelo', lunar_silver: 'Prateado Lunar', coastal_blue: 'Azul Costeiro', midnight_cherry: 'Vermelho Cereja Meia-Noite',
    menu_title: 'Controlos', not_affiliated: 'Sem ligação à Tesla, Inc.', off_short: 'Desl.',
    menu_edit: 'Ordenar', menu_done: 'Concluído', menu_reset: 'Repor', menu_drag: 'Arrastar para ordenar',
    wc_session: 'Última sessão', wc_total: 'Total', wc_t_pcb: 'Temperatura da placa', wc_t_handle: 'Temperatura da pega', wc_t_mcu: 'Temperatura do processador', wc_cur: 'Corrente', wc_volt: 'Tensão', wc_power: 'Potência',
  },
  // alemão: tradução enviada por dedeyo no pedido #2 (29/11/2026), revista
  de: {
    sc_climate: 'Klima', sc_windows: 'Fenster', sec_security: 'Sicherheit', sec_climate: 'Klima', sec_charging: 'Laden', sec_access: 'Türen & Fenster', sec_actions: 'Schnellaktionen',
    lock: 'Türen', sentry: 'Wächter-Modus', valet: 'Valet-Modus', climate: 'Klimaanlage', defrost: 'Enteisen', steering_heat: 'Lenkradheizung', steering_level: 'Lenkradheizung (Stufe)',
    seat_fl: 'Fahrersitz', seat_fr: 'Beifahrersitz', seat_rl: 'Rücksitz links', seat_rr: 'Rücksitz rechts',
    charge: 'Laden', charge_port: 'Ladeanschluss', charge_limit: 'Ladelimit', charge_amps: 'Ladestrom',
    frunk: 'Frunk', trunk: 'Kofferraum', windows: 'Fenster lüften', flash: 'Lichthupe', honk: 'Hupen', wake: 'Aufwecken', homelink: 'HomeLink', boombox: 'Boombox', keyless: 'Schlüsselloses Fahren',
    locked: 'Verriegelt', unlocked: 'Entriegelt', on: 'An', off: 'Aus', open: 'Offen', closed: 'Geschlossen', vented: 'Spalt offen',
    s_open: 'Öffnen', s_close: 'Schließen', s_vent: 'Lüften', s_unlock: 'Entriegeln', s_lock: 'Verriegeln', press: 'Ausführen',
    parked: 'Geparkt', driving: 'Fährt', charging_s: 'Lädt', plugged: 'Eingesteckt', complete: 'Laden abgeschlossen', asleep: 'Schläft', offline: 'Offline', home: 'Zuhause', away: 'Unterwegs',
    until: 'bis', left: 'übrig', inside: 'Innen', outside: 'Außen', odometer: 'Kilometerstand', tyres: 'Reifen',
    confirm: 'Bestätigen', cancel: 'Abbrechen', close: 'Schließen', confirm_q: 'Bist du sicher?',
    m_lock: 'Jeder, der neben dem Auto steht, kann es dann öffnen.', m_frunk: 'Der Frunk muss von Hand geschlossen werden.', m_trunk: '', v_unlock: 'Entriegeln', v_open: 'Öffnen', v_ok: 'Bestätigen', v_enable: 'Aktivieren', c_lock: 'Auto entriegeln?', c_frunk: 'Frunk öffnen?', c_trunk: 'Kofferraum öffnen?', c_valet: 'Valet-Modus ändern?', c_keyless: 'Schlüsselloses Fahren aktivieren?',
    door_open: 'Tür offen', doors_open: 'Türen offen', update: 'Software-Update verfügbar', no_car: 'Kein Tesla gefunden. Wähle dein Auto in den Karteneinstellungen.',
    model_credit: '3D-Modell', failed: 'Befehl fehlgeschlagen', hand_trunk: 'Der Kofferraum muss von Hand geschlossen werden.', seat_heat: 'Heizen', seat_cool: 'Belüften', seat_mode: 'Heizen oder belüften', done_ok: 'Erledigt', temp: 'Temperatur',
    s_off: 'Aus', s_low: 'Niedrig', s_med: 'Mittel', s_high: 'Hoch', amps: 'A',
    ed_device: 'Auto', ed_car_model: '3D-Modell', ed_interior: 'Innenraum', int_white: 'Weiß', int_black: 'Schwarz', ed_name: 'Name (optional)', ed_color: 'Lackfarbe', ed_theme: 'Design', ed_shortcuts: 'Schnelltasten (untere Reihe)', ed_menu: 'Steuerung im Menü',
    ed_teslamate: 'TeslaMate-Daten (optional)', ed_teslamate_help: 'Akku, Laden, Türen und Reifen kommen dann von TeslaMate, das häufiger aktualisiert. Die Schaltflächen nutzen weiterhin das Auto oben.', ed_auto_car: 'Automatisch gefunden', ed_readonly: 'nur Anzeige, keine Schaltflächen',
    ed_drive_side: 'Lenkrad', ds_lhd: 'Linkslenker', ds_rhd: 'Rechtslenker', ed_drive_side_help: 'Bei Rechtslenkern (Großbritannien, Australien, Japan…) sind Fahrersitz und Fahrertüren rechts.',
    ed_charger: 'Ladestation neben dem Auto', wc_plugged: 'Nur wenn eingesteckt', wc_always: 'Immer', wc_off: 'Nie',
    ed_charger_help: 'Wall Connector beim Laden an einer normalen (AC-)Ladestation, Supercharger beim Schnellladen. "Immer" zeigt den Wall Connector auch, wenn das Auto nicht eingesteckt ist, mit aufgerolltem Kabel.',
    ed_auto: 'Wie Home Assistant', ed_light: 'Hell', ed_dark: 'Dunkel', ed_height: 'Höhe (optional, z. B. 720px)', ed_feedback: '"Idee vorschlagen" und "Problem melden" anzeigen', fb_idea: 'Idee vorschlagen', fb_bug: 'Problem melden',
    pearl_white: 'Pearl White', stealth_grey: 'Stealth Grey', quicksilver: 'Quicksilver', diamond_black: 'Diamond Black', solid_black: 'Solid Black', ultra_red: 'Ultra Red', deep_blue: 'Deep Blue', marine_blue: 'Marine Blue', red_multicoat: 'Red Multi-Coat', midnight_silver: 'Midnight Silver', silver_metallic: 'Silver Metallic', glacier_blue: 'Glacier Blue', frost_blue: 'Frost Blue', lunar_silver: 'Lunar Silver', coastal_blue: 'Coastal Blue', midnight_cherry: 'Midnight Cherry Red',
    menu_title: 'Steuerung', not_affiliated: 'Nicht mit Tesla, Inc. verbunden', off_short: 'Aus',
    menu_edit: 'Anordnen', menu_done: 'Fertig', menu_reset: 'Zurücksetzen', menu_drag: 'Zum Anordnen ziehen',
    wc_session: 'Letzte Ladung', wc_total: 'Gesamt', wc_t_pcb: 'Platinentemperatur', wc_t_handle: 'Steckertemperatur', wc_t_mcu: 'Prozessortemperatur', wc_cur: 'Strom', wc_volt: 'Spannung', wc_power: 'Leistung',
  },
};

// volante à direita (drive_side: rhd): o banco da frente esquerdo passa a ser o do passageiro e o direito o do condutor
export const SEAT_SWAP = { seat_fl: 'seat_fr', seat_fr: 'seat_fl' };
// e o banco do condutor aparece sempre primeiro nas listas (pedido do Diogo, 08/12/2026)
export function driverFirst(keys, rhd) {
  const a = keys.indexOf('seat_fl'), b = keys.indexOf('seat_fr');
  if (!rhd || a < 0 || b < 0) return keys;
  const k = keys.slice(); k[a] = 'seat_fr'; k[b] = 'seat_fl'; return k;
}

export function lang(hass) {
  const l = ((hass && (hass.locale && hass.locale.language || hass.language)) || 'en').toLowerCase();
  return l.startsWith('pt') ? 'pt' : l.startsWith('de') ? 'de' : 'en';
}
export function t(hass, key) {
  const L = STR[lang(hass)];   // texto vazio ('') também conta: não mostrar o nome da chave
  return L && L[key] != null ? L[key] : STR.en[key] != null ? STR.en[key] : key;
}
