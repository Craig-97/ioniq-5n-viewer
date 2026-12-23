# sh shot.sh car : close pictures next to the same views of the source are made by raw.py
S=$(dirname "$0"); "$S/../../../../.venv/bin/python" -I "$S/close.py" $1 c_$1.jpg ${2:-0} "((3.0,.7,2.5),(.8,.35,1.3),18)" "((1.6,1.1,4.6),(.3,.6,2),24)" "((1.4,1.0,-4.6),(.3,.6,-2),26)" "((-1.6,1.6,2.8),(-.3,.95,.2),26)"
