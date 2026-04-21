#!/bin/bash
#===============================================================================


inputDIR="/media/danbiajujumiguel/T7/ttbar_BH_analysis/input_lhe/lhe_files_100tev_BH_signals/"
outputROOTDIR="/media/danbiajujumiguel/T7/ttbar_BH_analysis/input_root/"

python3 LHEConverter.py -i ${inputDIR}100tev_n4_md4_mbh10.lhe -o ${outputROOTDIR}100tev_n4_md4_mbh10_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n4_md6_mbh10.lhe -o ${outputROOTDIR}100tev_n4_md6_mbh10_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n6_md4_mbh8.lhe -o ${outputROOTDIR}100tev_n6_md4_mbh8_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n6_md4_mbh9.lhe -o ${outputROOTDIR}100tev_n6_md4_mbh9_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n6_md4_mbh10.lhe -o ${outputROOTDIR}100tev_n6_md4_mbh10_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n6_md6_mbh10.lhe -o ${outputROOTDIR}100tev_n6_md6_mbh10_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n7_md4_mbh10.lhe -o ${outputROOTDIR}100tev_n7_md4_mbh10_converted.root
python3 LHEConverter.py -i ${inputDIR}100tev_n7_md6_mbh10.lhe -o ${outputROOTDIR}100tev_n7_md6_mbh10_converted.root