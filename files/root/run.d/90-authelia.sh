if [ "`whoami`" != "root" ]; then
	echo "Script must be run as root"
	exit 1
fi

function start_authelia()
{
	while true; do
		/usr/local/bin/python3 /app/main/backend/config.py

		if [ ! -f /data/users.yaml ]; then
			echo "" > /data/users.yaml
			chown www:www /data/users.yaml
		fi
		
		sudo -u www /usr/local/bin/authelia --config /data/config.yaml
		sleep 5
	done
}

function stop_authelia()
{
	echo "Stop authelia"
	pkill authelia
}

case "$1" in
	start)
		start_authelia
	;;
	
	stop)
		stop_authelia
	;;
	
	restart)
		stop_authelia
		start_authelia
	;;
	
	*)
		echo "Usage: $0 {start|stop|restart}"

esac