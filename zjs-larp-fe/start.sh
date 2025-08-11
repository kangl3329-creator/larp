DIR_NAME="/zjs-larp"

git pull
npm run build
sudo rm -rf "/usr/share/nginx/html${DIR_NAME}"
sudo cp -r  ./dist "/usr/share/nginx/html${DIR_NAME}"
sudo cp -r  ../resource /usr/share/nginx/html/resource
sudo chmod -R 777 /usr/share/nginx/html
sudo systemctl restart nginx