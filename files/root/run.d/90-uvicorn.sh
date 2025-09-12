if [ "`whoami`" != "root" ]; then
	echo "Script must be run as root"
	exit 1
fi

function start_uvicorn()
{
	# Setup environment
	export PYTHONDONTWRITEBYTECODE=1
	
	# Get reload param
	reload=""
	if [ "$CLOUD_ENV" = "dev" ]; then
		reload="--reload"
	fi
	
	# Run app
	cd /app/main/backend
	exec sudo -u www /usr/local/bin/uvicorn server:web --host 0.0.0.0 --port 80 $reload
}

function stop_app()
{
	PID=`pgrep -f "$1"`
	for id in $PID
	do
		app=`pgrep -P $id`
		sudo kill -s 9 $app $id > /dev/null 2>/dev/null
	done
}

function stop_uvicorn()
{
	echo "Stop uvicorn"
	stop_app "multiprocessing"
	stop_app "uvicorn server:web"
}

case "$1" in
	start_reload)
		export CLOUD_ENV=dev
		start_uvicorn
	;;
	
	start)
		start_uvicorn
	;;
	
	stop)
		stop_uvicorn
	;;
	
	restart)
		stop_uvicorn
		start_uvicorn
	;;
	
	*)
		echo "Usage: $0 {start|stop|restart}"

esac