# -*- coding: utf-8 -*-

import os, yaml, socket

def resolve(hostname):
	try:
		return socket.gethostbyname(hostname)
	except socket.gaierror as e:
		return "127.0.0.1"

config = {
	"server": {
		"address": "tcp://127.0.0.1/9091",
	},
	"authentication_backend": {
		"file": {
			"path": "/data/users.yaml",
			"watch": True,
		},
	},
	"access_control": {
		"default_policy": "deny",
		"rules": [
			{
				"domain": os.getenv("DOMAIN"),
				"policy": "one_factor",
			},
		],
	},
	"identity_validation": {
		"reset_password": {
			"jwt_secret": os.getenv("JWT_SECRET"),
			"jwt_lifespan": "604800",
			"jwt_algorithm": "HS256",
		},
	},
	"session": {
		"name": "authelia_session",
		"same_site": "lax",
		"inactivity": "7d",
		"expiration": "7d",
		"remember_me": "7d",
		"cookies": [
			{
				"domain": os.getenv("DOMAIN"),
				"authelia_url": "https://" + os.getenv("DOMAIN") + "/login",
			}
		],
	},
	"storage": {
		"encryption_key": os.getenv("DB_SECRET"),
		"postgres": {
			"address": "tcp://" + os.getenv("DB_HOST") + "/",
			"database": os.getenv("DB_NAME"),
			"username": os.getenv("DB_USERNAME"),
			"password": os.getenv("DB_PASSWORD"),
		},
	},
	"notifier": {
		"filesystem": {
			"filename": "/data/notification.txt",
		},
	},
}

with open("/data/config.yaml", "w") as f:
	yaml.dump(config, f, default_flow_style=False, allow_unicode=True)
