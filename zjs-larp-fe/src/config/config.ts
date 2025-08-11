import devConfig from "@/config/devConfig.ts";
import prodConfig from "@/config/prodConfig.ts";
const getConfig = () => {
    switch (process.env.NODE_ENV) {
        case "development":
            return devConfig;
        case "production":
            return prodConfig;
        default:
            return devConfig;
    }
};

const config = getConfig();

export default config;