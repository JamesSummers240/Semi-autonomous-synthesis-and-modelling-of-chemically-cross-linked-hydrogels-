from opentrons import protocol_api

import pandas as pd

#dataframe = pd.read_csv('C:\\Users\\js23acc\\Desktop\\ROUND_1.csv')
dataframe = pd.read_csv('/var/lib/jupyter/notebooks/Jamie/ROUND_1.csv')

HEMA = dataframe["HEMA V"]
STOCKA = dataframe["V from stock A"]
STOCKB = dataframe["V from stock B"]
STOCKC = dataframe["V from stock C"]
ADDNWATER = dataframe["Additional Water V needed"]
    
def run(protocol: protocol_api.ProtocolContext): 

    eppendorf = protocol.load_labware("opentrons_24_tuberack_eppendorf_1.5ml_safelock_snapcap", 4) 
    falcon = protocol.load_labware("opentrons_15_tuberack_falcon_15ml_conical", 7)
    twenty_tips = protocol.load_labware("opentrons_96_tiprack_20ul", 5)
    thousand_tips = protocol.load_labware("opentrons_96_tiprack_1000ul", 6)

    left_pipette = protocol.load_instrument("p1000_single_gen2", "left", tip_racks=[thousand_tips])
    right_pipette = protocol.load_instrument("p20_single_gen2", "right", tip_racks=[twenty_tips])
    
    eppendorfs = ["A1","A2","A3","A4","A5","A6"]

    # Function to calculate the height of liquid in the Falcon tube based on current volume
    def calculate_height(volume, conical_volume=1250, conical_height=20.55,
                         cylinder_height_per_1000=5.4, min_height=2):
        if volume <= conical_volume:
            return min_height + (conical_height - min_height) * (volume / conical_volume)
        else:
            remaining_volume = volume - conical_volume
            return conical_height + (remaining_volume / 1000) * cylinder_height_per_1000

    # Initialize a dictionary to track the volumes in each Falcon tube (in microliters)
    falcon_volumes = {
        'A1': 4000,  # a
        'A2': 1000,  # stock a
        'A3': 1000,  # stock b
        'A4': 1000,  # stock c
        'A5': 2000,  # water
    }

    # Function to aspirate from the middle of the liquid for left pipette
    def aspirate_middle(left_pipette, volume, tube, liquid_volume):
        height = calculate_height(falcon_volumes[tube])  # Get the current liquid height
        middle_height = height / 2  # Aspirate from the middle of the liquid
        left_pipette.aspirate(volume, falcon[tube].bottom(z=middle_height))  # Aspirate from the middle of the liquid

    # Function to aspirate from the middle of the liquid for right pipette
    def aspirate_middle(right_pipette, volume, tube, liquid_volume):
        height = calculate_height(falcon_volumes[tube])  # Get the current liquid height
        middle_height = height / 2  # Aspirate from the middle of the liquid
        right_pipette.aspirate(volume, falcon[tube].bottom(z=middle_height))  # Aspirate from the middle of the liquid        
        
    # hema
    for volume, tube in zip(HEMA, eppendorfs):
        if volume != 0:
            while volume > 0:
                left_pipette.pick_up_tip()
                transfer_volume = min(volume, 1000)
                aspirate_middle(left_pipette, transfer_volume, 'A1', falcon_volumes['A1'])  # Aspirate from the middle
                left_pipette.touch_tip(falcon['A1'])
                left_pipette.move_to(eppendorf[tube].top())  # Move to the top before dispensing
                left_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                left_pipette.blow_out(eppendorf[tube])
                left_pipette.touch_tip(eppendorf[tube])
                falcon_volumes['A1'] -= transfer_volume  # Update volume after transfer
                volume -= transfer_volume
                left_pipette.drop_tip()
    # For STOCKA
    for volume, tube in zip(STOCKA, eppendorfs):
        if volume != 0:
            while volume > 0:
                right_pipette.pick_up_tip()
                transfer_volume = min(volume, 20)
                aspirate(right_pipette, transfer_volume, 'A2', falcon_volumes['A2'])  # Aspirate from the bottom
                right_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                right_pipette.blow_out(eppendorf[tube])
                right_pipette.touch_tip(eppendorf[tube])
                volume -= transfer_volume
                falcon_volumes['A2'] -= transfer_volume  # Update volume after transfer
                right_pipette.drop_tip()

    
    # egdma
    for volume, tube in zip(STOCKB, eppendorfs):
        if volume != 0:
            while volume > 0:
                right_pipette.pick_up_tip()
                transfer_volume = min(volume, 20)
                aspirate_middle(right_pipette, transfer_volume, 'A3', falcon_volumes['A3'])  # Aspirate from the middle
                right_pipette.touch_tip(falcon['A3'])
                right_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                right_pipette.blow_out(eppendorf[tube])
                right_pipette.touch_tip(eppendorf[tube])
                volume -= transfer_volume
                falcon_volumes['A3'] -= transfer_volume  # Update volume after transfer
                right_pipette.drop_tip()


    # LAP
    for volume, tube in zip(STOCKC, eppendorfs):
        if volume != 0:
            if volume < 100:
                while volume > 0:
                    right_pipette.pick_up_tip()
                    transfer_volume = min(volume, 20)
                    aspirate_middle(right_pipette, transfer_volume, 'A4', falcon_volumes['A4'])  # Aspirate from the middle
                    right_pipette.touch_tip(falcon['A4'])
                    right_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                    right_pipette.blow_out(eppendorf[tube])
                    right_pipette.touch_tip(eppendorf[tube])
                    volume -= transfer_volume
                    right_pipette.drop_tip()
            else:
                while volume > 0:
                    left_pipette.pick_up_tip()
                    transfer_volume = min(volume, 1000)
                    aspirate_middle(left_pipette, transfer_volume, 'A4', falcon_volumes['A4'])  # Aspirate from the middle
                    left_pipette.touch_tip(falcon['A4'])
                    left_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                    left_pipette.blow_out(eppendorf[tube])
                    left_pipette.touch_tip(eppendorf[tube])
                    volume -= transfer_volume
                    falcon_volumes['A4'] -= transfer_volume  # Update volume after transfer
                    left_pipette.drop_tip()

# WATER
    for volume, tube in zip(ADDNWATER, eppendorfs):
        if volume != 0:
            if volume < 100:
                while volume > 0:
                    right_pipette.pick_up_tip()
                    transfer_volume = min(volume, 20)
                    aspirate_middle(right_pipette, transfer_volume, 'A5', falcon_volumes['A5'])  # Aspirate from the middle
                    right_pipette.touch_tip(falcon['A5'])
                    right_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                    right_pipette.blow_out(eppendorf[tube])
                    right_pipette.touch_tip(eppendorf[tube])
                    volume -= transfer_volume
                    right_pipette.drop_tip()
            else:
                while volume > 0:
                    left_pipette.pick_up_tip()
                    transfer_volume = min(volume, 1000)
                    aspirate_middle(left_pipette, transfer_volume, 'A5', falcon_volumes['A5'])  # Aspirate from the middle
                    left_pipette.touch_tip(falcon['A5'])
                    left_pipette.dispense(transfer_volume, eppendorf[tube], rate=0.4)
                    left_pipette.blow_out(eppendorf[tube])
                    left_pipette.touch_tip(eppendorf[tube])
                    volume -= transfer_volume
                    falcon_volumes['A5'] -= transfer_volume  # Update volume after transfer
                    left_pipette.drop_tip()
