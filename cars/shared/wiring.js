// what belongs to the car's wiring: wires, harnesses and the connectors on them, not the brackets that hold them
export const isWiring = p => !!p && (!!p.colors || /\b(wires?|wiring|harness|connectors?|lead)\b|(actuator|switch|module|relay) plug|(battery|mirror|transceiver|switch|starter|alternator) cable/i.test(p.name) && !/bracket|bolt|screw|grommet|nut\b/i.test(p.name));
