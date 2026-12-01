# 3D Models

## YOLO person-following robot

`YOLO_Person_Following_Robot.step`

![YOLO robot](yolo_robot_preview.png)

- Two-layer wooden chassis with brass standoffs, 4 × TT gear motors, 65 mm wheels
- Lower deck: L298N motor driver, 5 V buck converter, HC-SR04 safety sensor at the front
- Upper deck: Raspberry Pi 5, 2 × 18650 battery holder, Pi Camera Module 3 on an SG90 pan servo

## Arduino human-following robot

`Human_Following_Robot.step`

![Arduino robot](3d_model_preview.png)

- Single plate, Arduino Uno + motor shield, SG90 servo and HC-SR04 on a mast

All dimensions are in millimetres. Standard parts use their real sizes (65 mm wheels, TT gear motors, SG90, HC-SR04, Raspberry Pi 5, Camera Module 3, L298N). The chassis plates are modelled on the common 4WD kit (250 × 140 mm) and may differ slightly from yours.

## Open in SolidWorks

1. **File → Open**, set the type to **STEP (\*.step; \*.stp)** and pick the file.
2. SolidWorks builds an assembly with one part per component, named and coloured.
3. **File → Save As → Assembly (\*.sldasm)** and choose **Save all** to save each part as a `.sldprt`.
4. To edit imported parts with features, run **FeatureWorks** on them (Tools → Add-Ins).

Both files also open in Fusion 360, FreeCAD, Onshape and Inventor.

## Edit or regenerate

The models are generated from Python with [CadQuery](https://cadquery.readthedocs.io):

```bash
pip install cadquery
cd cad-source
python3 robot_yolo.py ../YOLO_Person_Following_Robot.step
python3 robot_base.py ../Human_Following_Robot.step
```

Change a dimension at the top of the script (for example `PL, PW` for the plate size or `UP_Z0` for the deck height) and run it again. Every part was checked for overlaps.
