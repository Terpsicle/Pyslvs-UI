#!/usr/bin/env bash
# Build executable with PyInstaller

APP=Pyslvs

########################################################################
# Create a virtual environment
########################################################################

cd "$(dirname "${0}")/.." || exit
REPODIR=${PWD}

# Run virtualenv
python -m venv ENV --copies
if [[ "$(uname)" == "Darwin" ]]; then
  source ENV/bin/activate
else
  source ENV/Scripts/activate
fi

# Show python and pip versions
python --version
python -m pip --version

# Install python dependencies
# The engine of this version is not on PyPI, so use its source folder
python -m pip install "${PYSLVS_ENGINE:-../pyslvs}" || exit
python -m pip install . || exit

########################################################################
# Pack executable
########################################################################

PYSLVSVER=$(python -c "from pyslvs_ui import __version__;print(__version__)")
COMPILERVER=$(python -c "import platform;print(''.join(platform.python_compiler().split()[:2]).replace('.', '').lower())")
SYSVER=$(python -c "import platform;print(platform.machine().lower())")
EXENAME=pyslvs-${PYSLVSVER}.${COMPILERVER}-${SYSVER}
if [[ "$(uname)" == "Darwin" ]] || [[ "$(uname)" == "Linux" ]]; then
  CONSOLE=-w
  ICON=icns
  ICON_PATH="pyslvs_ui/icons:pyslvs_ui/icons"
  SPLASH=
else
  CONSOLE=-w
  ICON=ico
  ICON_PATH="pyslvs_ui/icons;pyslvs_ui/icons"
  # Shown at once, since unpacking the executable takes several seconds
  SPLASH="--splash pyslvs_ui/icons/line/splash.png"
fi

# Run PyInstaller
python -m pip install PyInstaller || exit
python -m PyInstaller ${CONSOLE} -F "${REPODIR}/scripts/entry.py" -n ${APP} \
  -i "pyslvs_ui/icons/main.${ICON}" \
  --add-data ${ICON_PATH} \
  --hidden-import numpy.core.multiarray \
  --hidden-import scipy.signal \
  ${SPLASH} \
  --additional-hooks-dir "${REPODIR}/scripts"
cd "${REPODIR}/dist" || exit
if [[ "$(uname)" == "Darwin" ]] || [[ "$(uname)" == "Linux" ]]; then
  ls -A -1
  mv ${APP} "${EXENAME}.run"
  mv ${APP}.app "${EXENAME}.app"
  "${EXENAME}.run" test
  7z a -tzip "${EXENAME}.zip" "${EXENAME}.app"
else
  mv ${APP}.exe "${EXENAME}.exe"
  "${EXENAME}.exe" test
  7z a -tzip "${EXENAME}.zip" "${EXENAME}.exe"
fi
